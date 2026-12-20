"""Abbina ai porti Eurostat le coordinate (latitudine e longitudine in gradi decimali).

Input : data/processed/port_flows_clean.csv (da split_grouped_ports.py)
        data/raw/wpi/ports.csv             (World Port Index, scaricato qui se manca)
        data/raw/unlocode/code-list.csv    (elenco UN/LOCODE, scaricato qui se manca)
Output: data/processed/port_coordinates.csv  (una riga per porto, con la fonte della coordinata)

Ordine delle fonti per ogni porto:
  1. World Port Index (NGA, copia di datahub.io): copre quasi tutti i porti commerciali.
  2. UN/LOCODE (UNECE, copia di datahub.io): coordinate in gradi e minuti, precisione ~1-2 km.
  3. Posizione del luogo da OpenStreetMap (OSM_PLACES) per i porti piccoli restanti, approssimata.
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

# Porti piccoli assenti da WPI e UN/LOCODE: posizione del luogo (paese, isola o impianto) trovata su
# OpenStreetMap con Nominatim e controllata a mano. Sono APPROSSIMAZIONI: il punto è il centro abitato
# o l'impianto, non il molo. Dati (c) OpenStreetMap contributors, licenza ODbL.
# Chiave = codice porto Eurostat senza prefisso paese; valore = (lat, lon, luogo cercato).
OSM_PLACES = {
    "DE017": (54.7174, 8.4958, "Föhr"),
    "DEBSK": (54.425, 11.1939, "Burgstaaken"),
    "DEDAG": (54.7307, 8.7131, "Dagebüll"),
    "DEGRD": (54.0958, 13.3815, "Greifswald"),
    "DELIS": (55.0171, 8.4357, "List auf Sylt"),
    "DENRD": (53.7124, 7.234, "Norderney"),
    "DEWED": (53.581, 9.7039, "Wedel"),
    "DKAIT": (55.6621, 11.0792, "Asnæsværket"),
    "DKARH": (55.6314, 12.4602, "Avedøre"),
    "DKASV": (55.6621, 11.0792, "Asnæsværket"),
    "DKAVE": (55.6314, 12.4602, "Avedøre"),
    "DKEIT": (55.0219, 9.4408, "Enstedværket"),
    "DKGED": (54.577, 11.9314, "Gedser"),
    "DKROR": (57.063, 9.9792, "Rørdal"),
    "DKSTG": (55.2113, 11.272, "Stigsnæs"),
    "DKSTT": (55.6834, 11.0994, "Kalundborg"),
    "DKSVV": (55.9719, 12.0174, "Frederiksværk"),
    "DKTHR": (54.6941, 11.3902, "Rødby"),
    "DKTYB": (56.6981, 8.2118, "Thyborøn"),
    "ESMJB": (28.0502, -14.3522, "Morro Jable"),
    "ESQFU": (28.7401, -13.8694, "Corralejo"),
    "ESQLY": (28.8632, -13.8299, "Playa Blanca"),
    "FI002": (60.4673, 26.9459, "Kotka"),
    "GRKLS": (34.9318, 24.8019, "Kaloi Limenes"),
    "GRPKE": (38.1524, 20.7733, "Poros (Cefalonia)"),
    "GRPTR": (37.5269, 23.4752, "Poros"),
    "GRRAF": (38.0204, 24.0073, "Rafina"),
    "GRRIO": (38.3019, 21.7826, "Rio"),
    "GRSKO": (39.1402, 23.6814, "Skopelos"),
    "GRSUD": (35.4871, 24.0659, "Souda"),
    "GRTSO": (40.7782, 24.7059, "Thasos"),
    "IEDDK": (54.0046, -6.4009, "Dundalk"),
    "IEDUB": (53.3471, -6.219, "Alexandra Basin, Dublin Port"),
    "IEKLN": (51.7057, -8.523, "Kinsale"),
    "IEROS": (52.2497, -6.3401, "Rosslare Harbour"),
    "IT004": (38.4693, 14.9565, "Lipari"),
    "ITFAL": (43.6207, 13.3844, "Falconara Marittima"),
    "REPDG": (-20.9355, 55.2917, "Le Port"),
    "SEKAX": (65.8589, 23.1403, "Kalix"),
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
