"""Divide in sedi singole i tre "porti" di Eurostat che raggruppano più porti.

Dal 2022 (Antwerp-Bruges, HAROPA) e dal 2011 (Zeeland Seaports) Eurostat pubblica un solo dato per più sedi.
Qui il totale del gruppo viene diviso con la quota che ogni sede aveva nell'ultimo anno in cui Eurostat
le pubblicava separate. La quota è calcolata per direzione (entrata e uscita) ed è una STIMA, non un dato
misurato: ogni riga divisa riporta `split_method`, `share` e `share_year`.
Ipotesi: dentro ogni direzione, la composizione per paese partner è la stessa per tutte le sedi.

Input : data/raw/eurostat/port_flows.csv   (da fetch_eurostat.py)
Output: data/processed/port_flows_clean.csv (stesse righe, con i tre gruppi sostituiti dalle sedi)
Uso:  python src/split_grouped_ports.py
"""
from pathlib import Path

import pandas as pd

from fetch_eurostat import get, jsonstat_to_df

ROOT = Path(__file__).resolve().parents[1]
PORT_FLOWS = ROOT / "data" / "raw" / "eurostat" / "port_flows.csv"
OUT = ROOT / "data" / "processed" / "port_flows_clean.csv"

SPLIT_METHOD = "estimated_from_last_separate_year"

# gruppo Eurostat -> (paese, anno delle quote, {codice sede Eurostat: nome})
GROUPS = {
    "BE_0BE003": ("be", 2021, {"BE_0BEANR": "Antwerpen (Antwerp)", "BE_0BEZEE": "Zeebrugge"}),
    "FR_1FR001": ("fr", 2021, {"FR_1FRLEH": "Le Havre", "FR_1FRURO": "Rouen"}),
    "NL_0NLZSP": ("nl", 2010, {"NL_0NLVLI": "Vlissingen", "NL_0NLTNZ": "Terneuzen"}),
}


def site_totals(country: str, year: int, sites: list[str]) -> pd.DataFrame:
    """Tonnellate (tutte le merci) per sede e direzione nell'anno indicato."""
    json = get(f"mar_go_am_{country}", {
        "rep_mar": sites, "par_mar": "TOTAL", "direct": ["IN", "OUT"], "cargo": "TOTAL",
        "natvessr": "TOTAL", "unit": "THS_T", "freq": "A",
        "sinceTimePeriod": year, "untilTimePeriod": year})
    if json is None:
        raise RuntimeError(f"Download delle quote non riuscito per {country} {year}")
    return jsonstat_to_df(json).pivot_table(index="rep_mar", columns="direct", values="value")


def compute_shares() -> pd.DataFrame:
    """Una riga per sede e direzione, con la quota sul totale del gruppo."""
    rows = []
    for group, (country, year, sites) in GROUPS.items():
        totals = site_totals(country, year, list(sites))
        for direction in ("IN", "OUT"):
            for site in sites:
                share = totals.loc[site, direction] / totals[direction].sum()
                rows.append((group, site, sites[site], direction, share, year))
    return pd.DataFrame(rows, columns=["group", "port", "port_name", "direction", "share", "share_year"])


def split_rows(flows: pd.DataFrame, shares: pd.DataFrame) -> pd.DataFrame:
    """Sostituisce le righe dei gruppi con una riga per sede, con le tonnellate moltiplicate per la quota."""
    in_group = flows["port"].isin(GROUPS)
    parts = flows[in_group].merge(shares, left_on=["port", "direction"],
                                  right_on=["group", "direction"], suffixes=("_group", ""))
    parts["thousand_tonnes"] = (parts["thousand_tonnes"] * parts["share"]).round(1)
    parts["port_locode"] = parts["port"].str[-5:]
    parts["split_method"] = SPLIT_METHOD
    parts = parts[[c for c in flows.columns] + ["split_method", "share", "share_year"]]
    return pd.concat([flows[~in_group], parts], ignore_index=True)


def check_totals(flows: pd.DataFrame, clean: pd.DataFrame) -> None:
    """Le sedi devono sommare al totale del gruppo, per anno e direzione (tolleranza: arrotondamenti)."""
    keys = ["year", "direction", "partner"]
    for group, (_, _, sites) in GROUPS.items():
        before = flows[flows["port"] == group].set_index(keys).thousand_tonnes
        after = clean[clean["port"].isin(sites)].groupby(keys).thousand_tonnes.sum()
        diff = (after.reindex(before.index) - before).abs().max()
        print(f"  {group}: differenza massima tra somma delle sedi e totale = {diff:.2f} migliaia di t")
        assert diff < 1, f"La somma delle sedi non torna per {group}"


def main() -> None:
    flows = pd.read_csv(PORT_FLOWS, keep_default_na=False)
    shares = compute_shares()
    print("Quote usate (per direzione):")
    print(shares.assign(share=(shares["share"] * 100).round(1)).to_string(index=False))
    clean = split_rows(flows, shares)
    print("Controllo somme:")
    check_totals(flows, clean)
    clean = clean.sort_values(["year", "country", "port", "direction", "partner"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT, index=False)
    print(f"-> {OUT.relative_to(ROOT)}: {len(clean)} righe (prima: {len(flows)})")


if __name__ == "__main__":
    main()
