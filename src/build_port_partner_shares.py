"""Calcola, per ogni porto, da quali paesi arriva e verso quali paesi parte la merce (in tonnellate e in %).

Input : data/processed/port_flows_clean.csv (da split_grouped_ports.py)
Output: data/processed/port_partner_shares.csv

Sono dati reali di Eurostat, senza stime: la percentuale è la quota di ogni paese partner sul totale
dichiarato dal porto, per anno e direzione (IN = merce che arriva, OUT = merce che parte).
Unica ipotesi, ereditata dalla divisione dei porti raggruppati: le sei sedi divise hanno la stessa
distribuzione dei partner del loro gruppo (vedi le colonne `split_method` e `share_year`).

Uso:  python src/build_port_partner_shares.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "port_flows_clean.csv"
OUTPUT = ROOT / "data" / "processed" / "port_partner_shares.csv"

# Le aree costiere (`subregion`, per esempio US_1) sono la scomposizione della riga paese (US):
# usarle insieme al paese conterebbe la merce due volte, quindi qui restano fuori.
# Tra i partner sconosciuti `UNK_NSP` è il totale: comprende già `UNK`, `AGG_NSP` e `OFF_NSP`, che vanno tolti.
UNKNOWN_TOTAL = "UNK_NSP"
GROUP_KEYS = ["year", "port", "direction"]
SHARE_DECIMALS = 6
# Una somma delle quote fuori da questo intervallo segnala un porto da guardare a mano.
SUM_LOW, SUM_HIGH = 0.95, 1.01


def load_flows() -> pd.DataFrame:
    # keep_default_na=False: il codice paese NA (Namibia) non deve diventare un valore vuoto
    flows = pd.read_csv(INPUT, keep_default_na=False)
    return flows[flows["port_kind"] == "port"]


def totals_declared(flows: pd.DataFrame) -> pd.Series:
    declared = flows[flows["partner_kind"] == "total"]
    return declared.groupby(GROUP_KEYS)["thousand_tonnes"].sum().rename("port_total")


def build_shares(flows: pd.DataFrame) -> pd.DataFrame:
    is_country = flows["partner_kind"] == "country"
    partners = flows[is_country | (flows["partner"] == UNKNOWN_TOTAL)]
    table = partners.merge(totals_declared(flows).reset_index(), on=GROUP_KEYS)
    table = table[table["port_total"] > 0].copy()
    table["partner_share"] = (table["thousand_tonnes"] / table["port_total"]).round(SHARE_DECIMALS)
    columns = ["year", "country", "port", "port_locode", "port_name", "direction", "partner", "partner_name",
               "partner_kind", "thousand_tonnes", "port_total", "partner_share", "split_method", "share_year"]
    return table[columns].sort_values(GROUP_KEYS + ["thousand_tonnes"], ascending=[True, True, True, False])


def report_checks(table: pd.DataFrame, flows: pd.DataFrame) -> None:
    sums = table.groupby(GROUP_KEYS)["partner_share"].sum()
    ok = sums.between(SUM_LOW, SUM_HIGH)
    print(f"Righe: {len(table)} | porti: {table['port'].nunique()} | anni: {sorted(table['year'].unique())}")
    print(f"Combinazioni porto-anno-direzione: {len(sums)} | con somma delle quote tra {SUM_LOW} e {SUM_HIGH}: {ok.sum()}")
    declared = totals_declared(flows)
    without = declared[(declared > 0) & ~declared.index.isin(sums.index)]
    print(f"Con totale dichiarato ma senza alcun partner: {len(without)}")
    latest = table[table["year"] == table["year"].max()]
    volume = latest.groupby("direction")["thousand_tonnes"].sum()
    print(f"Anno {table['year'].max()}: tonnellate con partner (mila): {volume.round(0).to_dict()}")


def main() -> None:
    flows = load_flows()
    table = build_shares(flows)
    table.to_csv(OUTPUT, index=False)
    report_checks(table, flows)
    print(f"-> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
