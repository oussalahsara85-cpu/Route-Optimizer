# Route Optimizer – Rete europea dei trasporti merci

Progetto di Logistics Data Analytics su **dati reali Eurostat**: individuare i corridoi e i porti dove si concentrano i flussi di merci in Europa, con mappe Kepler.gl e dashboard Power BI.

> Stato: in costruzione. Vedi [ROADMAP.md](ROADMAP.md).

## Obiettivo
Capire dove passa la merce in Europa e dove la rete dipende troppo da pochi corridoi o porti, per dare indicazioni operative su rischio e capacità.

## Dati
Tutti i dati sono **reali**, scaricati dall'API pubblica di Eurostat con [src/fetch_eurostat.py](src/fetch_eurostat.py).

| File | Contenuto |
|---|---|
| `data/raw/eurostat/road_flows.csv` | Tonnellate di merci su strada tra coppie di paesi europei (tabella `road_go_ia_lgtt`, 2021–2025) |
| `data/raw/eurostat/port_flows.csv` | Tonnellate in entrata e in uscita per porto e paese partner (tabelle `mar_go_am_<paese>`, 2023–2025) |

Descrizione delle colonne in [docs/data_dictionary.md](docs/data_dictionary.md).

## Limiti dei dati
- Eurostat pubblica **quantità aggregate** (migliaia di tonnellate), non spedizioni singole. Non ci sono tempi di consegna, ritardi o costi.
- I colli di bottiglia si identificano quindi in modo indiretto: concentrazione dei flussi su pochi corridoi o porti e squilibri tra merci in entrata e in uscita.
- Il progetto è un'**analisi di rete aggregata**: mostra quante tonnellate si muovono tra paesi e tra porti e paesi, non il percorso di singole spedizioni. I dati non dicono da quale porto parta una spedizione specifica, né come strada e porto si colleghino.
- Per i porti il partner è un paese o un'area, non un altro porto.
- Dal 2022 Eurostat dà un solo dato per Antwerp-Bruges e per HAROPA (e dal 2011 per Zeeland Seaports). Le sedi sono state separate con la quota dell'ultimo anno in cui erano pubblicate separate: sono **stime**, dichiarate nelle colonne `split_method` e `share_year`.
- Alcuni paesi hanno dati riservati (per esempio l'Estonia nei porti).
- **Voci non localizzabili.** Due voci di Eurostat non sono porti: i dati riservati dell'Estonia (più porti uniti) e i trasbordi nave-nave in Grecia (19.394 mila tonnellate nel 2025, lo 0,6% dei porti). Restano nei **totali** (per paese e generale), che così coincidono con Eurostat. Sono invece esclusi dalle mappe e dai KPI e dalle classifiche per singolo porto, e il notebook mostra una riga di riconciliazione con il volume non localizzato.

## Struttura
| Cartella | Contenuto |
|---|---|
| `data/raw` | Dati scaricati, non modificati |
| `data/processed` | Dati puliti per analisi e Power BI |
| `notebooks` | Analisi in Jupyter |
| `src` | Script |
| `maps` | Mappe Kepler.gl esportate (HTML/JSON) |
| `powerbi` | File `.pbix` e screenshot |
| `docs` | Dizionario dati e note |

## Strumenti
Python (pandas), Kepler.gl, Jupyter, Power BI, Git/GitHub.

## Come riprodurre
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/fetch_eurostat.py          # scarica i dati in data/raw/eurostat
python src/split_grouped_ports.py     # divide i tre porti raggruppati in sedi singole
python src/build_port_coordinates.py  # coordinate dei porti in data/processed
python src/build_country_centroids.py # punto di riferimento di ogni paese in data/processed
```

## Fonti
- Eurostat, [trasporto merci su strada](https://ec.europa.eu/eurostat/statistics-explained/index.php/Road_freight_transport_statistics) e statistiche sui porti marittimi (`mar_go_am_*`).
- Coordinate dei porti: [World Port Index](https://msi.nga.mil/Publications/WPI) (NGA) e [UN/LOCODE](https://unece.org/trade/cefact/unlocode-code-list-country-and-territory) (UNECE), nelle copie di [datahub.io](https://datahub.io/core/world-port-index). Condizioni di riuso da verificare prima della pubblicazione finale.
- Punti di Taiwan e Kosovo: [Natural Earth](https://www.naturalearthdata.com/) (dominio pubblico).
- Punti dei paesi: © EuroGeographics per i confini amministrativi, tramite [Eurostat GISCO](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/territorial-units-statistics).
- Posizione di 35 porti minori: [EMODnet Human Activities](https://emodnet.ec.europa.eu/en/human-activities) (livello `portlocations`, dal dataset GISCO di Eurostat). Condizioni di riuso da verificare.
- Posizione di 5 porti minori: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (licenza ODbL), approssimata al centro abitato.
- Il riuso richiede la citazione della fonte. Le condizioni vanno verificate sul sito Eurostat prima della pubblicazione finale.

## Flusso di lavoro Git
```powershell
git add .
git commit -m "Descrizione breve della modifica"
git push
```
Un commit per ogni passo concluso della roadmap.

## Risultati
_Da completare a fine progetto._
