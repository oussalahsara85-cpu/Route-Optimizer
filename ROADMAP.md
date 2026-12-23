# Roadmap – Route Optimizer Europa (Kepler.gl + Power BI)

Aggiorna le caselle `[ ]` → `[x]` man mano che avanzi, poi fai commit.
Ogni fase termina con un commit su GitHub (vedi "Flusso di lavoro Git" nel README).

## Fase 0 – Setup
- [x] Struttura cartelle del progetto
- [x] Repository Git inizializzato e collegato a GitHub
- [x] Ambiente Python (venv + pandas, jupyter, keplergl)
- [x] Area geografica: Europa, solo dati reali (Eurostat)

## Fase 1 – Dati
- [x] Script `src/fetch_eurostat.py` (download da API Eurostat)
- [x] `data/raw/eurostat/road_flows.csv` (flussi stradali tra paesi)
- [x] `data/raw/eurostat/port_flows.csv` (flussi porto → paese partner)
- [ ] Dizionario dati in `docs/data_dictionary.md`
- [x] Divisione dei 3 porti raggruppati in sedi singole (`src/split_grouped_ports.py`, quote stimate)
- [x] Coordinate dei porti (`src/build_port_coordinates.py`, 99,4% dei volumi coperti)
- [x] Punti di riferimento dei paesi (`src/build_country_centroids.py`)
- [ ] Controlli di qualità: valori mancanti, zeri, aggregati da escludere

## Fase 2 – Analisi (solo con dati disponibili)
- [ ] Notebook `01_flussi_europei.ipynb`: pulizia e KPI
- [ ] Corridoi stradali: quota dei flussi, concentrazione (per esempio primi 10 corridoi)
- [ ] Download dei dati trimestrali e dei camion stranieri per la nota sulla Cechia (script riproducibile in `src/`, file in `data/raw/eurostat/`)
- [ ] Squilibri: merci caricate vs scaricate per paese
- [ ] Porti: concentrazione per paese e per porto, dipendenza da pochi partner
- [ ] Confronto strada vs mare per paese
- [ ] Regola per le voci non localizzabili (Estonia riservata, trasbordi nave-nave in Grecia): nei totali, fuori da mappe e KPI per porto, con riga di riconciliazione ai totali Eurostat
- [ ] Valutazione della robustezza: cosa succede se un corridoio o un porto si ferma

## Fase 3 – Mappe Kepler.gl
- [ ] Layer archi (flussi tra paesi) con spessore proporzionale alle tonnellate
- [ ] Layer punti (porti) con dimensione proporzionale ai volumi
- [ ] Flussi "a fascio" per i porti divisi (Anversa/Zeebrugge, Le Havre/Rouen, Vlissingen/Terneuzen): due linee separate, ciascuna con spessore proporzionale alla quota stimata, che partono dalle due sedi e si uniscono in un unico filone fino al paese di destinazione
- [ ] Filtri interattivi (anno, direzione, tipo)
- [ ] Export `maps/route_map.html` e config JSON

## Fase 4 – Dashboard Power BI
- [ ] Esportare CSV puliti in `data/processed/`
- [ ] Modello dati e misure DAX
- [ ] Pagine: Panoramica, Corridoi stradali, Porti, Squilibri
- [ ] Nota sui dati cechi, ben visibile (pagina Corridoi stradali o Panoramica), con due grafici che mostrano l'anomalia:
  - serie trimestrale 2021–2026 della merce dalla Cechia verso Germania, Austria e Slovacchia (`road_go_iq_ltt`), con il livello che cambia dal primo trimestre del 2025;
  - confronto 2021–2025 tra camion cechi e camion di quei paesi sulle stesse rotte (`road_go_ia_ugtt`), come indice con 2021 = 100;
  - testo: cosa sappiamo, cosa no, e la riga "variazione 2024 → 2025 con e senza la Cechia" (+2,4% contro +0,2%);
  - filtro "Cechia sì/no" per le sole tendenze: i totali sono sempre completi, come in Eurostat
- [ ] Screenshot e file `.pbix` in `powerbi/`

## Fase 5 – Portfolio
- [ ] README finale con problema, metodo, limiti, risultati e raccomandazioni
- [ ] Video dimostrativo 30–60 s
- [ ] Post LinkedIn + link al repository

## Possibile estensione
Cercare una fonte reale per tempi di attesa o ritardi (frontiere, porti), oggi assente nei dati Eurostat.

## KPI chiave
Quota dei primi corridoi sul totale · indice di concentrazione dei flussi · saldo caricato/scaricato per paese · volumi per porto · quota strada vs mare
