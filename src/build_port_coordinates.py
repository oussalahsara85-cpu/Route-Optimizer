"""Abbina ai porti Eurostat le coordinate (latitudine e longitudine in gradi decimali).

Input : data/processed/port_flows_clean.csv (da split_grouped_ports.py)
        data/raw/wpi/ports.csv             (World Port Index, scaricato qui se manca)
        data/raw/unlocode/code-list.csv    (elenco UN/LOCODE, scaricato qui se manca)
Output: data/processed/port_coordinates.csv  (una riga per porto, con la fonte della coordinata)

Ordine delle fonti per ogni porto:
  1. World Port Index (NGA, copia di datahub.io): copre quasi tutti i porti commerciali.
  2. UN/LOCODE (UNECE, copia di datahub.io): coordinate in gradi e minuti, precisione ~1-2 km.
  3. EMODnet (EMODNET_PORTS): posizione del porto dal dataset GISCO di Eurostat, per i porti piccoli assenti da 1 e 2.
  4. Posizione del luogo da OpenStreetMap (OSM_PLACES) per i porti piccoli restanti, approssimata.
Uso:  python src/build_port_coordinates.py
"""
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
PORT_FLOWS = ROOT / "data" / "processed" / "port_flows_clean.csv"
WPI_CSV = ROOT / "data" / "raw" / "wpi" / "ports.csv"
LOCODE_CSV = ROOT / "data" / "raw" / "unlocode" / "code-list.csv"
OUT = ROOT / "data" / "processed" / "port_coordinates.csv"
WPI_URL = "https://raw.githubusercontent.com/datasets/world-port-index/main/data/ports.csv"
LOCODE_URL = "https://raw.githubusercontent.com/datasets/un-locode/main/data/code-list.csv"

# Porti assenti da WPI e UN/LOCODE per cui EMODnet (Human Activities, livello `portlocations`, costruito sul
# dataset GISCO di Eurostat) ha un punto sul porto, verificato a mano contro il punto di OpenStreetMap.
# Chiave = codice porto Eurostat senza prefisso paese; valore = (lat, lon, fonte indicata da EMODnet).
EMODNET_PORTS = {
    "DENRD": (53.700500, 7.165894, "GISCO"),            # Norderney
    "FI002": (60.436514, 26.885793, "Port of HaminaKotka"),  # HaminaKotka (Mussalo; include anche Hamina)
    "DKAVE": (55.601074, 12.482910, "GISCO"),           # Avedøreværkets Havn
    "DKARH": (55.601074, 12.482910, "GISCO, punto di Avedøreværkets Havn: stessa area portuale"),  # Avedore Rastofhavn
    "DKTHR": (54.658000, 11.352426, "Tunnel Harbour Rødbyhavn"),  # Tunnel Port Rødby
    "GRPTR": (37.499878, 23.450684, "GISCO"),           # Poros Troizinias
    "GRSKO": (39.124512, 23.729492, "GISCO"),           # Skopelos
    "GRSHA": (40.666077, 23.701477, "GISCO"),           # Stavros Chalkidikis
    "DEBSK": (54.421326, 11.189087, "GISCO"),  # Burgstaaken/Fehmarn
    "DEDAG": (54.730103, 8.688110, "GISCO"),  # Dagebüll
    "DEGRD": (54.099915, 13.383728, "GISCO"),  # Greifswald
    "DELIS": (55.018127, 8.440491, "GISCO"),  # List/Sylt
    "DEWED": (53.570679, 9.693726, "GISCO"),  # Wedel-Schulau
    "DKAIT": (55.659710, 11.079476, "Inter Terminals Nordics"),  # Asnæs Inter Terminal
    "DKASV": (55.665527, 11.084473, "GISCO"),  # Asnæsværkets Havn
    "DKEIT": (55.022000, 9.441204, "Inter Terminals Nordics"),  # Ensted Inter Terminal
    "DKGED": (54.572327, 11.926880, "GISCO"),  # Gedser
    "DKROR": (57.065674, 9.971924, "GISCO"),  # Aalborg Portland (Cementfabrikken Rordal)
    "DKSTG": (55.213074, 11.243713, "GISCO"),  # Stigsnæsværkets Havn
    "DKSTT": (55.666504, 11.092529, "GISCO"),  # Statoil-Havnen
    "DKSVV": (55.960693, 12.004272, "GISCO"),  # Frederiskværk Havn (Frederiksværk Stålvalseværk)
    "DKTYB": (56.697083, 8.218323, "GISCO"),  # Thyborøn
    "ESMJB": (28.050000, -14.333333, "UN/LOCODE"),  # Morro Jable
    "ESQFU": (28.741500, -13.863000, "Marine Traffic"),  # Corralejo
    "GRKLS": (34.928345, 24.801708, "GISCO"),  # Kaloi Limenes Rethymnou
    "GRPKE": (38.147705, 20.787109, "GISCO"),  # Poros Kefallinias
    "GRRAF": (38.017700, 24.017700, "GISCO"),  # Rafina
    "GRRIO": (38.312683, 21.779907, "GISCO"),  # Rio
    "GRSUD": (35.489685, 24.064880, "GISCO"),  # Souda Bay
    "GRTSO": (40.781494, 24.711304, "GISCO"),  # Thasos
    "IEDDK": (54.007690, -6.387695, "GISCO"),  # Dundalk
    "IEDUB": (53.347840, -6.223930, "GISCO"),  # Dublin
    "IEKLN": (51.701477, -8.517700, "GISCO"),  # Kinsale
    "IEROS": (52.255493, -6.338623, "GISCO"),  # Rosslare Harbour
    "REPDG": (-20.935931, 55.282345, "GISCO"),  # Port Réunion (ex Pointe-des-Galets) (Réunion)
    "SEKAX": (65.852905, 23.133118, "GISCO"),  # Kalix
}

# Porti piccoli assenti da WPI e UN/LOCODE: posizione del luogo (paese, isola o impianto) trovata su
# OpenStreetMap con Nominatim e controllata a mano. Sono APPROSSIMAZIONI: il punto è il centro abitato
# o l'impianto, non il molo. Dati (c) OpenStreetMap contributors, licenza ODbL.
# Chiave = codice porto Eurostat senza prefisso paese; valore = (lat, lon, luogo cercato).
OSM_PLACES = {
    "DE017": (54.69121, 8.57278, "Wyk auf Föhr, molo dei traghetti (ipotesi: porto dell'isola)"),
    "ESQLY": (28.8581, -13.83482, "Estación Marítima del Puerto de Playa Blanca"),
    "IT004": (38.4693, 14.9565, "Lipari (ipotesi: la serie di Lipari fino al 2018 continua come Eolie)"),
    "ITFAL": (43.6391, 13.3789, "Raffineria API, Falconara Marittima"),  # terminali in mare non localizzati
}

LOCODE_COORD = (r"(?P<lat_d>\d{2})(?P<lat_m>\d{2})(?P<lat_h>[NS]) "
                r"(?P<lon_d>\d{3})(?P<lon_m>\d{2})(?P<lon_h>[EW])")
HARBOR_RANK = {"Large": 0, "Medium": 1, "Small": 2, "Very Small": 3}


def download(url: str, target: Path) -> None:
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(url, timeout=180)
    response.raise_for_status()
    target.write_bytes(response.content)


def load_wpi() -> pd.DataFrame:
    """World Port Index: una riga per codice, preferendo il porto più grande se il codice è doppio."""
    wpi = pd.read_csv(WPI_CSV, dtype=str, keep_default_na=False)
    wpi["locode"] = wpi["unlocode"].str.replace(" ", "", regex=False).str.upper()
    wpi["lat"] = pd.to_numeric(wpi["latitude"], errors="coerce")
    wpi["lon"] = pd.to_numeric(wpi["longitude"], errors="coerce")
    wpi["rank"] = wpi["harbor_size"].map(HARBOR_RANK).fillna(9)
    wpi = wpi[(wpi["locode"] != "") & wpi["lat"].notna() & wpi["lon"].notna()]
    return wpi.sort_values("rank").drop_duplicates("locode")[["locode", "lat", "lon"]]


def load_locode() -> pd.DataFrame:
    """UN/LOCODE: converte le coordinate da gradi e minuti a gradi decimali."""
    raw = pd.read_csv(LOCODE_CSV, dtype=str, keep_default_na=False)
    raw["locode"] = raw["Country"] + raw["Location"]
    parts = raw["Coordinates"].str.extract(LOCODE_COORD).dropna()
    lat = parts["lat_d"].astype(int) + parts["lat_m"].astype(int) / 60
    lon = parts["lon_d"].astype(int) + parts["lon_m"].astype(int) / 60
    return pd.DataFrame({
        "locode": raw.loc[parts.index, "locode"],
        "lat": lat.where(parts["lat_h"] == "N", -lat),
        "lon": lon.where(parts["lon_h"] == "E", -lon),
    }).drop_duplicates("locode")


def find_coordinates(ports: pd.DataFrame) -> pd.DataFrame:
    tables = {"world_port_index": load_wpi().set_index("locode"),
              "unlocode": load_locode().set_index("locode")}

    def lookup(code: str):
        for name, table in tables.items():
            if code in table.index:
                row = table.loc[code]
                return round(float(row["lat"]), 4), round(float(row["lon"]), 4), name
        return None

    rows = []
    for port in ports.itertuples():
        found = lookup(port.port_locode)
        if found is None and port.port_locode in EMODNET_PORTS:
            lat, lon, origin = EMODNET_PORTS[port.port_locode]
            found = (lat, lon, f"emodnet ({origin})")
        if found is None and port.port_locode in OSM_PLACES:
            lat, lon, place = OSM_PLACES[port.port_locode]
            found = (lat, lon, f"openstreetmap ({place})")
        rows.append((port.port, *(found or (None, None, None))))
    return pd.DataFrame(rows, columns=["port", "lat", "lon", "coord_source"])


def main() -> None:
    download(WPI_URL, WPI_CSV)
    download(LOCODE_URL, LOCODE_CSV)
    flows = pd.read_csv(PORT_FLOWS, keep_default_na=False)
    ports = (flows[flows["port_kind"] == "port"]
             [["port", "port_locode", "port_name", "country"]].drop_duplicates())
    result = ports.merge(find_coordinates(ports), on="port")

    # Controllo: quanta parte dei volumi dell'ultimo anno ha coordinate
    last_year = flows["year"].max()
    volume = (flows[(flows["year"] == last_year) & (flows["port_kind"] == "port")
                    & (flows["partner_kind"] == "total")]
              .groupby("port")["thousand_tonnes"].sum().rename("tonnes_last_year"))
    check = result.merge(volume, left_on="port", right_index=True, how="left")
    found = check["lat"].notna()
    print(f"Porti: {len(check)} | con coordinate: {found.sum()} | senza: {(~found).sum()}")
    print(f"Volumi {last_year} coperti: {check.loc[found, 'tonnes_last_year'].sum() / check['tonnes_last_year'].sum():.1%}")
    sources = check["coord_source"].fillna("nessuna").str.split(" \\(").str[0]
    print("Fonti:", sources.value_counts().to_dict())
    print("Porti senza coordinate, per volume:")
    print(check[~found].nlargest(10, "tonnes_last_year")
          [["port", "port_name", "country", "tonnes_last_year"]].to_string(index=False))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT, index=False)
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
