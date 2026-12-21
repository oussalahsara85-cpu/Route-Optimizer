"""Scarica da Eurostat (API pubblica, JSON-stat) i flussi merci europei.

Output in data/raw/eurostat/:
  road_flows.csv  - tonnellate caricate nel paese `origin` e scaricate nel paese `destination`
                    (tabella road_go_ia_lgtt, trasporto stradale internazionale, tutte le merci)
  port_flows.csv  - tonnellate in entrata/uscita per porto dichiarante e paese/area partner
                    (tabelle mar_go_am_<paese>, porti principali, tutte le merci)

Fonte: Eurostat, riuso consentito con citazione della fonte.
Uso:  python src/fetch_eurostat.py
"""
from pathlib import Path

import pandas as pd
import requests

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "eurostat"
LAST_YEARS = 5  # ultimi anni disponibili

# Paesi con porti marittimi principali (codici Eurostat)
PORT_COUNTRIES = ["be", "bg", "cy", "de", "dk", "ee", "el", "es", "fi", "fr", "hr",
                  "ie", "it", "lt", "lv", "mt", "nl", "pl", "pt", "ro", "se", "si"]


def jsonstat_to_df(j: dict) -> pd.DataFrame:
    """Converte una risposta JSON-stat in tabella lunga (una riga per cella)."""
    ids, sizes = j["id"], j["size"]
    cats = [list(j["dimension"][d]["category"]["index"]) for d in ids]
    labels = {d: j["dimension"][d]["category"].get("label", {}) for d in ids}
    values = j.get("value", {})
    if isinstance(values, list):
        values = {i: v for i, v in enumerate(values) if v is not None}
    rows = []
    for flat, val in values.items():
        flat = int(flat)
        rec, rest = {}, flat
        for d, n, c in zip(reversed(ids), reversed(sizes), reversed(cats)):
            rest, k = divmod(rest, n)
            rec[d] = c[k]
        rec["value"] = val
        rows.append(rec)
    df = pd.DataFrame(rows)
    df.attrs["labels"] = labels
    return df


def get(code: str, params: dict) -> dict | None:
    r = requests.get(API + code, params=params, timeout=300)
    if r.status_code != 200:
        print(f"  ! {code}: HTTP {r.status_code} {r.text[:150]!r}")
        return None
    return r.json()


def fetch_road() -> pd.DataFrame:
    print("Strada: road_go_ia_lgtt ...")
    j = get("road_go_ia_lgtt", {"tra_type": "TOTAL", "nst07": "TOTAL", "unit": "THS_T",
                                "freq": "A", "lastTimePeriod": LAST_YEARS})
    df = jsonstat_to_df(j)
    names = df.attrs["labels"]
    df = df.rename(columns={"geo": "origin", "c_unload": "destination", "time": "year",
                            "value": "thousand_tonnes"})
    df["origin_name"] = df["origin"].map(names["geo"])
    df["destination_name"] = df["destination"].map(names["c_unload"])
    df["year"] = df["year"].astype(int)
    # Tolgo le righe aggregate (UE, area euro...): servono solo i paesi singoli
    is_country = lambda s: s.str.fullmatch(r"[A-Z]{2}")
    df = df[is_country(df["origin"]) & is_country(df["destination"])]
    df = df[df["origin"] != df["destination"]]
    return df[["year", "origin", "origin_name", "destination", "destination_name",
               "thousand_tonnes"]].sort_values(["year", "origin", "destination"])


def classify_ports(df: pd.DataFrame) -> pd.DataFrame:
    """Toglie i totali nazionali e aggiunge `port_kind`, `port_locode` e `partner_kind`."""
    # Tolgo i totali nazionali (codice di 2 lettere) e classifico le altre voci:
    #   port        = porto singolo, codice CC_<area><LOCODE>, es. NL_0NLRTM (Rotterdam)
    #   other_ports = voce "altri porti" di un'area
    #   area        = aggregato di costa (es. DE_1 "Germany: North Sea")
    df = df[df["port"].str.len() > 2].copy()
    df["port_kind"] = "port"
    df.loc[df["port_name"].str.contains("other ports", case=False, na=False), "port_kind"] = "other_ports"
    df.loc[~df["port"].str.fullmatch(r"[A-Z]{2}_\d[A-Z0-9]{5}"), "port_kind"] = "area"
    df["port_locode"] = df["port"].str[-5:].where(df["port_kind"] == "port")
    # Partner: TOTAL (somma, da non sommare ai singoli), paese, sotto-area di un paese (es. US_3), ignoto
    df["partner_kind"] = "country"
    df.loc[df["partner"].str.contains("_"), "partner_kind"] = "subregion"
    df.loc[df["partner"] == "CN_X_HK", "partner_kind"] = "country"  # Cina esclusa Hong Kong: è la Cina intera
    df.loc[df["partner"] == "TOTAL", "partner_kind"] = "total"
    df.loc[df["partner"].isin(["UNK"]) | df["partner"].str.endswith("_NSP"), "partner_kind"] = "unknown"
    return df


def fetch_ports() -> pd.DataFrame:
    print("Porti: mar_go_am_<paese> ...")
    frames = []
    for cc in PORT_COUNTRIES:
        code = f"mar_go_am_{cc}"
        j = get(code, {"direct": ["IN", "OUT"], "cargo": "TOTAL", "natvessr": "TOTAL",
                       "unit": "THS_T", "freq": "A", "lastTimePeriod": 3})
        if j is None or not j.get("value"):
            print(f"  - {cc.upper()}: nessun dato")
            continue
        df = jsonstat_to_df(j)
        names = df.attrs["labels"]
        df["port_name"] = df["rep_mar"].map(names["rep_mar"])
        df["partner_name"] = df["par_mar"].map(names["par_mar"])
        df["country"] = cc.upper()
        frames.append(df)
        print(f"  + {cc.upper()}: {len(df)} righe")
    df = pd.concat(frames, ignore_index=True)
    df = df.rename(columns={"rep_mar": "port", "par_mar": "partner", "direct": "direction",
                            "time": "year", "value": "thousand_tonnes"})
    df["year"] = df["year"].astype(int)
    df = classify_ports(df)
    return df[["year", "country", "port", "port_locode", "port_name", "port_kind", "direction",
               "partner", "partner_name", "partner_kind", "thousand_tonnes"]].sort_values(
        ["year", "country", "port", "direction", "partner"])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    road = fetch_road()
    road.to_csv(OUT / "road_flows.csv", index=False)
    print(f"-> road_flows.csv: {len(road)} righe")
    ports = fetch_ports()
    ports.to_csv(OUT / "port_flows.csv", index=False)
    print(f"-> port_flows.csv: {len(ports)} righe")
