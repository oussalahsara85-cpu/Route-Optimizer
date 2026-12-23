"""Mappa di prova: porti del 2025 e, per il porto scelto, le rotte verso i paesi partner europei."""
from pathlib import Path

import pandas as pd
from keplergl import KeplerGl

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
OUTPUT = Path(__file__).resolve().parents[1] / "maps" / "mappa_di_prova.html"
YEAR = 2025
ROUTES_PER_PORT = 8
START_PORT = "Rotterdam"
# Sfondo gratuito, senza chiave. Attribuzione: OpenFreeMap, OpenMapTiles, dati di OpenStreetMap.
BASEMAP_URL = "https://tiles.openfreemap.org/styles/positron"
# Europa: i paesi che dichiarano porti o strade, piu i vicini senza dati propri.
EUROPE = set("AL AT BA BE BG CH CY CZ DE DK EE EL ES FI FO FR GI HR HU IE IS IT LI LT LU LV "
             "MD ME MK MT NL NO PL PT RO RS RU SE SI SK TR UA UK XK".split())


def read(name):
    return pd.read_csv(PROCESSED / name, keep_default_na=False)


def build_tables():
    flows = read("port_flows_clean.csv")
    flows = flows[(flows.year == YEAR) & (flows.port_kind == "port")]
    ports = read("port_coordinates.csv")[["port_locode", "lat", "lon"]]
    ports = ports[ports.lat != ""].astype({"lat": float, "lon": float}).drop_duplicates("port_locode")
    countries = read("country_centroids.csv")[["country", "country_name", "lat", "lon"]]

    totals = flows[flows.partner_kind == "total"].pivot_table(
        index=["port_locode", "port_name"], columns="direction",
        values="thousand_tonnes", aggfunc="sum", fill_value=0).reset_index()
    totals["mila_tonnellate"] = totals["IN"] + totals["OUT"]
    totals = totals[totals.mila_tonnellate > 0].rename(columns={"IN": "entrata", "OUT": "uscita"})
    points = totals.merge(ports, on="port_locode")

    europe = flows[(flows.partner_kind == "country") & flows.partner.isin(EUROPE)
                   & (flows.partner != flows.country)]
    # Il punto della Russia e il centro del paese, in Siberia: il filo sarebbe fuorviante.
    far = europe[europe.partner == "RU"].thousand_tonnes.sum()
    europe = europe[europe.partner != "RU"]
    print(f"Flussi con la Russia non disegnati: {far:,.0f} mila t")
    routes = (europe.groupby(["port_locode", "port_name", "partner"], as_index=False)
              .thousand_tonnes.sum()
              .sort_values("thousand_tonnes", ascending=False)
              .groupby("port_locode").head(ROUTES_PER_PORT)
              .merge(ports, on="port_locode")
              .merge(countries.rename(columns={"country": "partner", "lat": "paese_lat",
                                               "lon": "paese_lon"}), on="partner")
              .rename(columns={"thousand_tonnes": "mila_tonnellate", "country_name": "paese"}))
    routes = routes[routes.mila_tonnellate > 0]
    print(f"Porti sulla mappa: {len(points)} su {len(totals)} "
          f"({points.mila_tonnellate.sum() / totals.mila_tonnellate.sum():.1%} dei volumi)")
    print(f"Porto iniziale {START_PORT}: {len(routes[routes.port_name == START_PORT])} rotte")
    return points.round(5), routes.round(5)


def layer(layer_id, layer_type, data_id, label, columns, color, vis, size_field=None, text=None):
    config = {"dataId": data_id, "label": label, "isVisible": True, "columns": columns,
              "color": color, "visConfig": vis}
    if text:
        config["textLabel"] = [{"field": {"name": text, "type": "string"}, "color": [20, 20, 20],
                                "size": 15, "anchor": "start", "alignment": "center", "offset": [8, 0]}]
    channels = {}
    if size_field:
        channels = {"sizeField": {"name": size_field, "type": "real"}, "sizeScale": "sqrt"}
    return {"id": layer_id, "type": layer_type, "config": config, "visualChannels": channels}


def map_config():
    layers = [
        layer("paesi", "point", "rotte", "Paesi di destinazione",
              {"lat": "paese_lat", "lng": "paese_lon"}, [200, 80, 20],
              {"radius": 6, "opacity": 1}, text="paese"),
        layer("porti", "point", "porti", "Porti", {"lat": "lat", "lng": "lon"}, [25, 90, 160],
              {"radiusRange": [2, 28], "opacity": 0.7}, size_field="mila_tonnellate"),
        layer("rotte", "line", "rotte", "Rotte del porto scelto",
              {"lat0": "lat", "lng0": "lon", "lat1": "paese_lat", "lng1": "paese_lon"}, [230, 110, 30],
              {"opacity": 0.8, "sizeRange": [2, 12]}, size_field="mila_tonnellate"),
    ]
    tooltip = {"porti": ["port_name", "entrata", "uscita"],
               "rotte": ["port_name", "paese", "mila_tonnellate"]}
    port_filter = {"id": "porto", "dataId": ["rotte"], "name": ["port_name"],
                   "type": "multiSelect", "value": [START_PORT]}
    return {"version": "v1", "config": {
        "visState": {"layers": layers, "filters": [port_filter], "interactionConfig": {"tooltip": {
            "enabled": True,
            "fieldsToShow": {k: [{"name": n, "format": None} for n in v] for k, v in tooltip.items()}}}},
        "mapState": {"latitude": 52, "longitude": 10, "zoom": 3.8},
        "mapStyle": {"styleType": "chiaro", "mapStyles": {"chiaro": {
            "id": "chiaro", "label": "Chiaro", "url": BASEMAP_URL, "icon": ""}}}}}


def main():
    points, routes = build_tables()
    OUTPUT.parent.mkdir(exist_ok=True)
    kepler = KeplerGl(data={"porti": points, "rotte": routes}, config=map_config())
    kepler.save_to_html(file_name=str(OUTPUT), center_map=False)
    print(f"Mappa salvata in {OUTPUT}")


if __name__ == "__main__":
    main()
