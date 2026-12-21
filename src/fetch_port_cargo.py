"""Scarica da Eurostat i flussi dei porti divisi per tipo di merce.

Output: data/raw/eurostat/port_flows_by_cargo.csv
  Come port_flows.csv, con in più `cargo` e `cargo_name`. La riga `cargo = TOTAL` è già la somma
  delle altre categorie: non sommarle insieme.

Tabelle: mar_go_am_<paese>, porti principali. Tipi di merce: rinfuse liquide, rinfuse secche,
container grandi, ro-ro (due tipi), altro.

Fonte: Eurostat, riuso consentito con citazione della fonte.
Uso:  python src/fetch_port_cargo.py
"""
import pandas as pd

from fetch_eurostat import OUT, PORT_COUNTRIES, classify_ports, get, jsonstat_to_df

LAST_YEARS = 3
# Codici dei tipi di merce (dimensione `cargo` di mar_go_am_*), per dividere le richieste troppo grandi
CARGO_CODES = ["TOTAL", "LBK", "DBK", "LCNT", "RO_MSP", "RO_MNSP", "OTH", "UNK"]
CARGO_TOTAL = "TOTAL"
# Una differenza tra la somma delle categorie e TOTAL oltre questa soglia (in %) va guardata a mano.
TOLERANCE = 0.01


def fetch_country(cc: str) -> list[dict]:
    """Una richiesta sola; se Eurostat la rifiuta perché troppo grande, una richiesta per tipo di merce."""
    base = {"direct": ["IN", "OUT"], "natvessr": "TOTAL", "unit": "THS_T", "freq": "A", "lastTimePeriod": LAST_YEARS}
    code = f"mar_go_am_{cc}"
    j = get(code, base)
    if j is not None:
        return [j]
    print(f"  ... {cc.upper()}: richiesta divisa per tipo di merce")
    parts = [get(code, base | {"cargo": cargo}) for cargo in CARGO_CODES]
    if any(part is None for part in parts):
        raise RuntimeError(f"{cc.upper()}: alcune richieste sono state rifiutate, il download sarebbe incompleto")
    return [part for part in parts if part.get("value")]


def fetch_port_cargo() -> pd.DataFrame:
    print("Porti per tipo di merce: mar_go_am_<paese> ...")
    frames = []
    for cc in PORT_COUNTRIES:
        answers = fetch_country(cc)
        if not answers:
            print(f"  - {cc.upper()}: nessun dato")
            continue
        parts = []
        for j in answers:
            df = jsonstat_to_df(j)
            names = df.attrs["labels"]
            df["port_name"] = df["rep_mar"].map(names["rep_mar"])
            df["partner_name"] = df["par_mar"].map(names["par_mar"])
            df["cargo_name"] = df["cargo"].map(names["cargo"])
            parts.append(df)
        df = pd.concat(parts, ignore_index=True)
        df["country"] = cc.upper()
        frames.append(df)
        print(f"  + {cc.upper()}: {len(df)} righe")
    df = pd.concat(frames, ignore_index=True)
    df = df.rename(columns={"rep_mar": "port", "par_mar": "partner", "direct": "direction",
                            "time": "year", "value": "thousand_tonnes"})
    df["year"] = df["year"].astype(int)
    df = classify_ports(df)
    return df[["year", "country", "port", "port_locode", "port_name", "port_kind", "direction", "cargo",
               "cargo_name", "partner", "partner_name", "partner_kind", "thousand_tonnes"]].sort_values(
        ["year", "country", "port", "direction", "cargo", "partner"])


def report_checks(df: pd.DataFrame) -> None:
    """La somma delle categorie deve dare TOTAL: è il controllo che il download sia completo."""
    keys = ["year", "port", "direction", "partner"]
    total = df[df["cargo"] == CARGO_TOTAL].set_index(keys)["thousand_tonnes"].rename("total")
    parts = df[df["cargo"] != CARGO_TOTAL].groupby(keys)["thousand_tonnes"].sum().rename("parts")
    both = pd.concat([total, parts], axis=1).fillna(0)
    both = both[both["total"] > 0]
    gap = (both["parts"] - both["total"]).abs() / both["total"]
    weight = both["total"]
    print(f"Combinazioni con TOTAL > 0: {len(both)} | entro {TOLERANCE:.0%}: {(gap <= TOLERANCE).sum()}")
    print(f"Volume entro {TOLERANCE:.0%}: {weight[gap <= TOLERANCE].sum() / weight.sum():.2%} del totale")
    print(f"Categorie presenti: {sorted(df['cargo'].unique())}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cargo = fetch_port_cargo()
    cargo.to_csv(OUT / "port_flows_by_cargo.csv", index=False)
    print(f"-> port_flows_by_cargo.csv: {len(cargo)} righe")
    report_checks(cargo)
