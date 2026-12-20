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
python src/build_port_partner_shares.py # provenienza e destinazione della merce di ogni porto, per paese
```

## Fonti e licenze
Condizioni verificate il 20 dicembre 2026 sulle pagine ufficiali o sui metadati delle fonti.

| Fonte | Uso nel progetto | Licenza o condizioni |
|---|---|---|
| [Eurostat](https://ec.europa.eu/eurostat/en/help/copyright-notice): trasporto merci su strada e statistiche sui porti (`mar_go_am_*`) | Tutti i flussi | Riuso libero, anche commerciale, **citando la fonte** (Decisione 2011/833/UE). Le modifiche ai dati vanno dichiarate e va inclusa una clausola di non responsabilità di Eurostat. I dati su paesi fuori da UE, EFTA e paesi candidati (per esempio Stati Uniti, Cina) **non si possono riusare a scopo commerciale**: il progetto è di portfolio, senza scopo commerciale. |
| [World Port Index](https://msi.nga.mil/Publications/WPI) (NGA), copia di [datahub.io](https://github.com/datasets/world-port-index) | Coordinate di 276 porti | Pubblico dominio negli Stati Uniti (opera del governo federale, 17 U.S.C. 105), secondo i metadati della copia. |
| [UN/LOCODE](https://unlocode.unece.org/) (UNECE), copia di [datahub.io](https://github.com/datasets/un-locode) | Coordinate di 162 porti | **Licenza non chiara.** Le condizioni del sito consentono l'uso personale e non commerciale, senza ridistribuzione né opere derivate. Il piè di pagina parla di CC BY 4.0 per gli standard UN/CEFACT, ma non dice se vale per la lista. Il progetto è non commerciale. Il file originale non è nel repository (`data/raw/unlocode/` è escluso da Git). |
| [EMODnet Human Activities](https://emodnet.ec.europa.eu/en/human-activities), livello `portlocations` | Coordinate di 35 porti | CC BY 4.0 (record "Main Ports" del catalogo EMODnet, che contiene il livello). Autori dei dati: Eurofish International Organisation e Cogea Srl, a partire dai dati Eurostat. |
| [Natural Earth](https://www.naturalearthdata.com/) | Punti di Taiwan e Kosovo | Pubblico dominio. |
| © EuroGeographics, tramite [Eurostat GISCO](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/territorial-units-statistics) | Punti dei paesi (confini) | La pagina GISCO dice che vale la nota di copyright di Eurostat (citazione della fonte) e che alcuni dataset hanno **regole specifiche**, che non siamo riusciti a leggere. Da una ricerca risulta uso non commerciale con avviso di copyright visibile. Da controllare a mano prima di pubblicare. |
| © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | Posizione di 5 porti minori (approssimata al centro abitato) | ODbL: citare la fonte. |

I file originali di UN/LOCODE, World Port Index e GISCO non sono nel repository. In `data/processed/port_coordinates.csv` e `country_centroids.csv` compaiono però le coordinate ricavate da queste fonti: la colonna `coord_source` (o `source`) dice da quale vengono.

## Flusso di lavoro Git
```powershell
git add .
git commit -m "Descrizione breve della modifica"
git push
```
Un commit per ogni passo concluso della roadmap.

## Risultati
_Da completare a fine progetto._
