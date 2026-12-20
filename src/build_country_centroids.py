"""Calcola un punto di riferimento (lat, lon) per ogni paese, per disegnare gli archi sulla mappa.

Input : data/raw/gisco/countries.geojson   (confini Eurostat GISCO, scaricati qui se manca)
        data/raw/naturalearth/countries.geojson  (Natural Earth, scaricato qui se manca)
Output: data/processed/country_centroids.csv  (una riga per paese, codici Eurostat: EL = Grecia, UK = Regno Unito)

Il punto è il centro del poligono più grande del paese (la terraferma, senza isole né territori d'oltremare).
Se il centro cade fuori dal paese si usa un punto interno ("representative_point").
Fonti: (c) EuroGeographics per i confini amministrativi, tramite Eurostat GISCO; Natural Earth (dominio pubblico)
per Taiwan e Kosovo, che non sono nei confini GISCO.
Uso:  python src/build_country_centroids.py
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
BOUNDARIES = ROOT / "data" / "raw" / "gisco" / "countries.geojson"
OUT = ROOT / "data" / "processed" / "country_centroids.csv"
ROAD_FLOWS = ROOT / "data" / "raw" / "eurostat" / "road_flows.csv"
PORT_FLOWS = ROOT / "data" / "processed" / "port_flows_clean.csv"
BOUNDARIES_URL = ("https://gisco-services.ec.europa.eu/distribution/v2/countries/geojson/"
                  "CNTR_RG_60M_2024_4326.geojson")
NATURAL_EARTH = ROOT / "data" / "raw" / "naturalearth" / "countries.geojson"
NATURAL_EARTH_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
                     "geojson/ne_50m_admin_0_countries.geojson")
EQUAL_AREA_CRS = "EPSG:6933"  # proiezione che conserva le aree: il centro non risulta deformato


# Paesi dei nostri flussi che non sono nei confini GISCO: poligoni da Natural Earth (dominio pubblico).
# codice Eurostat -> codice ISO a 3 lettere usato da Natural Earth
NATURAL_EARTH_ISO3 = {"TW": "TWN", "XK": "KOS"}
# Codici Eurostat che indicano un paese già presente con un altro codice.
ALIASES = {"CN_X_HK": "CN"}  # Cina esclusa Hong Kong


def download(url: str, target: Path) -> None:
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    target.write_bytes(response.content)


def points_from_polygons(countries: gpd.GeoDataFrame, source: str) -> pd.DataFrame:
    """Un punto per paese. `countries` ha le colonne `code`, `name` e `geometry`."""
    countries = countries.to_crs(EQUAL_AREA_CRS)
    rows = []
    for country in countries.itertuples():
        parts = list(country.geometry.geoms) if country.geometry.geom_type == "MultiPolygon" else [country.geometry]
        mainland = max(parts, key=lambda polygon: polygon.area)
        point, method = mainland.centroid, "centroid"
        if not mainland.contains(point):
            point, method = mainland.representative_point(), "representative_point"
        rows.append((country.code.strip(), country.name, point, method))
    points = gpd.GeoSeries([row[2] for row in rows], crs=EQUAL_AREA_CRS).to_crs("EPSG:4326")
    return pd.DataFrame({
        "country": [row[0] for row in rows],
        "country_name": [row[1] for row in rows],
        "lat": points.y.round(4),
        "lon": points.x.round(4),
        "method": [row[3] for row in rows],
        "source": source,
    })


def reference_points() -> pd.DataFrame:
    gisco = gpd.read_file(BOUNDARIES).rename(columns={"CNTR_ID": "code", "NAME_ENGL": "name"})
    table = points_from_polygons(gisco, "GISCO")
    natural_earth = gpd.read_file(NATURAL_EARTH)
    natural_earth = natural_earth[natural_earth["ADM0_A3"].isin(NATURAL_EARTH_ISO3.values())]
    natural_earth = natural_earth.assign(
        code=natural_earth["ADM0_A3"].map({iso3: code for code, iso3 in NATURAL_EARTH_ISO3.items()}),
        name=natural_earth["NAME"])
    extra = points_from_polygons(natural_earth, "Natural Earth")
    aliases = pd.DataFrame([table[table["country"] == target].iloc[0].to_dict()
                            | {"country": alias, "method": f"alias_of_{target}"}
                            for alias, target in ALIASES.items()], columns=table.columns)
    return pd.concat([table, extra, aliases], ignore_index=True)


def report_coverage(points: pd.DataFrame) -> None:
    """Controllo: quali paesi dei nostri flussi non hanno un punto, e quante tonnellate pesano."""
    known = set(points["country"])
    road = pd.read_csv(ROAD_FLOWS, keep_default_na=False)
    ports = pd.read_csv(PORT_FLOWS, keep_default_na=False)
    ports = ports[(ports["port_kind"] == "port") & (ports["partner_kind"] == "country")]
    for name, codes in {"strada (origine)": road["origin"], "strada (destinazione)": road["destination"],
                        "porti (partner)": ports["partner"]}.items():
        missing = sorted(set(codes) - known)
        print(f"{name}: {codes.nunique()} paesi, senza punto: {missing or 'nessuno'}")


def main() -> None:
    download(BOUNDARIES_URL, BOUNDARIES)
    download(NATURAL_EARTH_URL, NATURAL_EARTH)
    points = reference_points()
    report_coverage(points)
    print("Metodo:", points["method"].value_counts().to_dict())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    points.to_csv(OUT, index=False)
    print(f"-> {OUT.relative_to(ROOT)}: {len(points)} paesi")


if __name__ == "__main__":
    main()
