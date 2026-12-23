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

| `data/raw/eurostat/port_flows_by_cargo.csv` | Come `port_flows.csv`, con il tipo di merce (rinfuse liquide e secche, container, ro-ro, altro). **Non è su GitHub** (23 MB): si rigenera con `src/fetch_port_cargo.py` |
| `data/processed/port_flows_clean.csv` | Flussi dei porti con i tre gruppi divisi in sedi singole (quote stimate) |
| `data/processed/port_coordinates.csv` | Coordinate di 478 porti su 480, con la fonte di ciascuna |
| `data/processed/country_centroids.csv` | Un punto di riferimento per paese |
| `data/processed/port_partner_shares.csv` | Per ogni porto, quota di ogni paese partner sul totale (entrata e uscita) |

Descrizione delle colonne in [docs/data_dictionary.md](docs/data_dictionary.md).

## Limiti dei dati
- Eurostat pubblica **quantità aggregate** (migliaia di tonnellate), non spedizioni singole. Non ci sono tempi di consegna, ritardi o costi.
- I colli di bottiglia si identificano quindi in modo indiretto: concentrazione dei flussi su pochi corridoi o porti e squilibri tra merci in entrata e in uscita.
- Il progetto è un'**analisi di rete aggregata**: mostra quante tonnellate si muovono tra paesi e tra porti e paesi, non il percorso di singole spedizioni. I dati non dicono da quale porto parta una spedizione specifica, né come strada e porto si colleghino.
- Per i porti il partner è un paese o un'area, non un altro porto.
- Dal 2022 Eurostat dà un solo dato per Antwerp-Bruges e per HAROPA (e dal 2011 per Zeeland Seaports). Le sedi sono state separate con la quota dell'ultimo anno in cui erano pubblicate separate: sono **stime**, dichiarate nelle colonne `split_method` e `share_year`.
- Alcuni paesi hanno dati riservati (per esempio l'Estonia nei porti).
- **Voci non localizzabili.** Due voci di Eurostat non sono porti: i dati riservati dell'Estonia (più porti uniti) e i trasbordi nave-nave in Grecia (19.394 mila tonnellate nel 2025, lo 0,6% dei porti). Restano nei **totali** (per paese e generale), che così coincidono con Eurostat. Sono invece esclusi dalle mappe e dai KPI e dalle classifiche per singolo porto, e il notebook mostra una riga di riconciliazione con il volume non localizzato.

## Qualità e affidabilità dei dati
Dati osservati di Eurostat, controllati quando possibile. **"Controllato" significa coerente e completo, non dimostrato vero**: sono le quantità dichiarate dai paesi a Eurostat e non abbiamo un riferimento esterno per confrontarle con la merce realmente movimentata.

**Verificato (anno 2025, salvo diversa indicazione)**
- *Provenienza della merce in entrata nei porti.* Per il **99,3%** del volume importato il paese di origine è dichiarato. Per 432 dei 450 porti con import (96%) la somma delle origini coincide con il totale del porto entro l'1%.
- *Quote dei partner* (`port_partner_shares.csv`, 2023–2025). Su 2.611 combinazioni porto-anno-direzione, 2.574 hanno la somma delle quote tra 0,95 e 1,01. Le altre 37 sono porti piccoli (603 mila tonnellate nel 2025).
- *Totali.* La divisione dei tre gruppi di porti conserva i totali di Eurostat (differenza 0,00 mila tonnellate per ogni gruppo). I totali dei porti singoli sono identici prima e dopo la divisione.
- *Coordinate.* 478 porti su 480 hanno una posizione (99,4% dei volumi). I due senza posizione sono aggregati che non sono porti.
- *Riconciliazione.* I totali per paese e il totale generale coincidono con Eurostat. Due voci non localizzabili restano nei totali e sono escluse da mappe e KPI per porto (vedi "Limiti dei dati").

**Confronto tra le due dichiarazioni dello stesso flusso (non pienamente coerenti)**
Ogni flusso tra due paesi compare due volte: come uscita dichiarata dal porto di partenza e come entrata dichiarata dal porto di arrivo. Sulle 362 coppie di paesi con entrambi i lati (solo paesi che trasmettono i dati dei porti):
- per le 110 coppie con almeno 1.000 mila tonnellate in partenza, il rapporto arrivo/partenza ha mediana 1,04 e il 50% centrale va da 0,95 a 1,25; il **56%** è entro ±20% e il 43% entro ±10%;
- in totale l'entrata è più alta dell'**11%** (668.799 contro 602.309 mila tonnellate);
- caso estremo, Paesi Bassi → Spagna: 3.736 dichiarati in partenza contro 7.551 in arrivo (2025), con lo stesso rapporto di circa 2 nel 2023 e nel 2024. La causa **non è verificata**. È noto che i porti olandesi hanno il 14,3% della merce in uscita con destinazione sconosciuta (gli altri paesi controllati stanno sotto l'1%): può spiegare una parte dello scarto, non dimostrato che lo spieghi tutto.

Non sappiamo quale dei due lati sia più affidabile, quindi nelle analisi non si sommano né si fondono: ogni analisi dichiara il lato usato. I flussi tra due paesi che trasmettono i dati vanno disegnati da un solo lato, e i flussi nazionali (da un porto a un altro dello stesso paese, 206 e 217 milioni di tonnellate in uscita e in entrata nel 2025) compaiono ai due capi.

**Dati stradali: cosa misurano**
Fonte: [metadati Eurostat `road_go`](https://ec.europa.eu/eurostat/cache/metadata/en/road_go_esms.htm), letti il 21 dicembre 2026.
- Il dato (`road_go_ia_lgtt`) è la merce **caricata dai veicoli registrati nel paese che dichiara** e scaricata in un altro paese. **Non misura il traffico totale su un corridoio**: i camion di un terzo paese sono in un'altra tabella, che non usiamo. Per esempio "Polonia → Germania" è merce caricata in Polonia da camion polacchi.
- È un'**indagine a campione**. Per i paesi grandi e per i totali l'errore standard è sotto il 5%; per i singoli corridoi piccoli può essere più alto (Eurostat non dà un valore). Eurostat segnala anche una **sottostima nota** della merce dichiarata.
- I veicoli piccoli (sotto 2–3,5 tonnellate, secondo il paese) non sono coperti.
- Nel 2022 e nel 2023 manca la Macedonia del Nord.
- **Anomalia: Cechia.** Il carico in uscita dalla Cechia cresce del 34,9% nel 2025 (27.078 → 36.531 mila tonnellate), mentre tutti gli altri paesi insieme sono a +0,2%. Cosa abbiamo verificato (Eurostat `road_go_iq_ltt`, `road_go_ta_tott`, `road_go_ia_ugtt`):
  - *È un cambio di livello, non un picco.* Verso Germania, Austria e Slovacchia la merce passa da circa 3.100–5.000 mila tonnellate a trimestre (2021–2024) a 6.700–7.400 dal primo trimestre del 2025, e resta lì per cinque trimestri.
  - *Riguarda tutto il trasporto internazionale ceco (2024 → 2025):* merce caricata in Cechia +35,2%, scaricata in Cechia +33,6%, cross-trade +17,4%, cabotaggio +22,2%. Il trasporto interno ceco è a +0,9%.
  - *Le tonnellate crescono più dei tonnellate-chilometro* (+35% contro +12% per la merce in uscita): la distanza media scende da 630 a 521 km.
  - *Non è un errore di Eurostat o nostro:* il Ministero dei Trasporti ceco riporta lo stesso aumento (merce internazionale +30,8%).
  - *Sulle stesse rotte, i camion degli altri paesi non crescono:* camion tedeschi (da CZ a DE) −3%, slovacchi −3%, austriaci +9% (base piccola), mentre i camion cechi sono a +42% (Germania), +103% (Austria), +52% (Slovacchia). Il salto sembra specifico dei camion cechi o dei loro dati, ma il controllo non è conclusivo (i camion stranieri trasportano molto meno, e anche i loro dati sono a campione).
  - *Anche nel 2020 c'è un salto simile* (tonnellate-chilometro totali +44%, in Europa −1%), mai spiegato nelle fonti che abbiamo letto.
  - **Cosa non sappiamo:** se è una crescita reale (più viaggi brevi verso i paesi vicini) o un cambio nella raccolta dei dati. I metadati cechi dichiarano la serie comparabile dal 2004 e non indicano interruzioni.
  - **Peso sui risultati:** il 92% dell'aumento del totale stradale 2024 → 2025 (+2,4%, 10.319 mila tonnellate) viene dalla Cechia; senza la Cechia il totale è a +0,2%. La Cechia pesa il 5,1% del totale nel 2021 e l'8,4% nel 2025. La quota dei primi 10 corridoi (38,0%) cambia poco (37,6% se i flussi cechi restassero al livello 2024).
  - **Come lo trattiamo:** i dati restano **come dichiarati da Eurostat**, in tutti i totali, che così coincidono con Eurostat. Le variazioni annuali mostrano accanto la versione senza la Cechia, e le tendenze dei corridoi cechi sono segnalate come anomale. Non si traggono conclusioni sul trend del trasporto europeo su strada nel 2025.

**Perché non c'è una mappa porto → porto**
Con i dati disponibili non si possono ricavare coppie di porti. Una stima proporzionale esiste (vedi [docs/metodo_stima_destinazioni.md](docs/metodo_stima_destinazioni.md)) ma, sulle 331 coppie di paesi tra paesi che trasmettono i dati, solo il 2,8% del volume va verso un paese con un unico porto di arrivo e solo il 9,4% ha un porto di arrivo con almeno l'80% della quota. Per il 59% del volume il primo porto di arrivo ha meno del 50%: la stima ripeterebbe in gran parte la dimensione dei porti. **Non è usata come risultato**; se verrà aggiunta, sarà un livello separato e dichiarato come stima.

**Ancora da verificare**
- La causa dello scarto tra le dichiarazioni di partenza e di arrivo (coppia Paesi Bassi → Spagna e altre).
- I 13 porti con copertura dell'import sotto il 95% e i 5 sopra il 101%.
- Le quote di divisione dei tre gruppi: molto datate per Zeeland (2010) e diverse tra entrata e uscita per Le Havre/Rouen (84/16 in entrata, 55/45 in uscita).
- Le ipotesi sulla posizione di Föhr (porto dei traghetti di Wyk), Eolie (porto di Lipari) e Avedore Rastofhavn (area del porto di Avedøreværket), e il punto di Falconara (sulla costa, i terminali sono in mare). Falconara e Ancona restano porti separati, come in Eurostat.
- I dati stradali: restano da controllare le 109 righe a zero. L'anomalia della Cechia è analizzata (vedi sopra) ma la causa non è nota. Non esiste un secondo lato per il confronto tra dichiarazioni.
- Licenza di UN/LOCODE (non chiara) e regole specifiche dei confini GISCO.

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
python src/fetch_port_cargo.py      # flussi dei porti per tipo di merce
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
| [EMODnet Human Activities](https://emodnet.ec.europa.eu/en/human-activities), livello `portlocations` | Coordinate di 36 porti | CC BY 4.0 (record "Main Ports" del catalogo EMODnet, che contiene il livello). Autori dei dati: Eurofish International Organisation e Cogea Srl, a partire dai dati Eurostat. |
| [Natural Earth](https://www.naturalearthdata.com/) | Punti di Taiwan e Kosovo | Pubblico dominio. |
| © EuroGeographics, tramite [Eurostat GISCO](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/territorial-units-statistics) | Punti dei paesi (confini) | La pagina GISCO dice che vale la nota di copyright di Eurostat (citazione della fonte) e che alcuni dataset hanno **regole specifiche**, che non siamo riusciti a leggere. Da una ricerca risulta uso non commerciale con avviso di copyright visibile. Da controllare a mano prima di pubblicare. |
| © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | Posizione di 4 porti minori (approssimata) | ODbL: citare la fonte. |
| [OpenFreeMap](https://openfreemap.org/) © [OpenMapTiles](https://openmaptiles.org/), dati di OpenStreetMap | Sfondo della mappa di prova | Gratuito, anche per uso commerciale, con attribuzione obbligatoria a OpenMapTiles e OpenStreetMap ([condizioni](https://openfreemap.org/tos/), verificate il 23 dicembre 2026). Lo sfondo si carica da internet quando si apre la mappa. |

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
