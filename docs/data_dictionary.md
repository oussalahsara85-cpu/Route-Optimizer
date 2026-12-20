# Dizionario dati

Fonte: Eurostat, API pubblica. Scaricati con `src/fetch_eurostat.py`. Unità: **migliaia di tonnellate** (`THS_T`).

## data/raw/eurostat/road_flows.csv
Trasporto stradale internazionale, tutte le merci e tutti i tipi di trasporto. Tabella `road_go_ia_lgtt`: merci **caricate** nel paese dichiarante e scaricate nel paese di destinazione.

| Colonna | Descrizione |
|---|---|
| `year` | Anno (2021–2025) |
| `origin` | Codice paese di carico (dichiarante) |
| `origin_name` | Nome del paese di carico |
| `destination` | Codice paese di scarico |
| `destination_name` | Nome del paese di scarico |
| `thousand_tonnes` | Migliaia di tonnellate |

Note: sono esclusi gli aggregati (UE27, area euro...) e i flussi con origine uguale a destinazione. Il dichiarante è solo il paese di carico. Alcune righe valgono 0.

## data/raw/eurostat/port_flows.csv
Merci dei porti principali. Tabelle `mar_go_am_<paese>`, tutti i tipi di carico e di nave.

| Colonna | Descrizione |
|---|---|
| `year` | Anno (2023–2025) |
| `country` | Paese del porto |
| `port` | Codice Eurostat del porto o dell'area, es. `NL_0NLRTM` |
| `port_locode` | Codice UN/LOCODE a 5 lettere (solo per `port_kind = port`), es. `NLRTM` |
| `port_name` | Nome del porto o dell'area |
| `port_kind` | `port` = porto singolo; `other_ports` = voce "altri porti"; `area` = aggregato costiero |
| `direction` | `IN` = merci in entrata, `OUT` = merci in uscita |
| `partner` | Codice del paese o dell'area partner |
| `partner_name` | Nome del partner |
| `partner_kind` | `country` = paese; `subregion` = sotto-area di un paese (es. `US_3`); `total` = totale di tutti i partner; `unknown` = non noto |
| `thousand_tonnes` | Migliaia di tonnellate |

## Attenzione quando si somma
- Le righe `partner_kind = total` sono già la somma degli altri partner. Non sommarle insieme ai singoli partner.
- Le `subregion` sono parte del loro paese: non sommarle insieme alla riga del paese.
- Per analisi sui singoli porti usare `port_kind = port`.
- Il codice partner `NA` (Namibia) viene letto da pandas come valore mancante: aprire il file con `keep_default_na=False`.
- L'Estonia ha solo una voce aggregata, per riservatezza dei dati.
