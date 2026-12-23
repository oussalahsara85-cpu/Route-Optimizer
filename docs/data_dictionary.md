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
| `partner_kind` | `country` = paese; `subregion` = sotto-area di un paese (es. `US_3`); `total` = totale di tutti i partner; `unknown` = non noto o non specificato (`UNK`, `*_NSP`) |
| `thousand_tonnes` | Migliaia di tonnellate |

## data/raw/eurostat/port_flows_by_cargo.csv
Come `port_flows.csv`, ma divisa per tipo di merce. Scaricato con `src/fetch_port_cargo.py` (tabelle `mar_go_am_<paese>`, 2023–2025). 236.824 righe. **Non è nel repository** (23 MB, escluso da `.gitignore`): chi lancia lo script ottiene lo stesso file.

Colonne come in `port_flows.csv`, più:

| Colonna | Significato |
|---|---|
| `cargo` | `TOTAL`, `LBK` (rinfuse liquide), `DBK` (rinfuse secche), `LCNT` (container grandi), `RO_MSP` (ro-ro, unità semoventi), `RO_MNSP` (ro-ro, unità non semoventi), `OTH` (altro), `UNK` (tipo sconosciuto) |
| `cargo_name` | Nome della categoria in inglese |

- La riga `TOTAL` è già la somma delle altre categorie: non sommarle insieme. Le righe `TOTAL` sono identiche a quelle di `port_flows.csv` (81.659 righe, nessuna differenza).
- Controllo: per 65.442 combinazioni su 69.642 la somma delle categorie coincide con `TOTAL` entro l'1%. Le altre 4.200 pesano lo 0,46% del volume e hanno scarti di pochi migliaia di tonnellate (arrotondamenti di Eurostat).
- Composizione dei porti nel 2025 (quota sul totale). In entrata: rinfuse liquide 43,8%, rinfuse secche 22,0%, container 20,4%, ro-ro 9,2%, altro 4,2%. In uscita: container 34,0%, rinfuse liquide 24,6%, rinfuse secche 17,1%, ro-ro 17,5%, altro 5,9%.
- Le categorie sono quelle del trasporto marittimo di Eurostat: non sono i gruppi merceologici (cereali, carbone...).
- Non è ancora stata usata nelle analisi né nelle tabelle elaborate.

## data/processed/port_flows_clean.csv
Come `port_flows.csv`, ma con i tre "porti" raggruppati da Eurostat sostituiti dalle sedi singole.
Creato da `src/split_grouped_ports.py`. Ha le stesse colonne di `port_flows.csv` più tre:

| Colonna | Descrizione |
|---|---|
| `split_method` | `estimated_from_last_separate_year` per le righe divise, vuoto per tutte le altre |
| `share` | Quota della sede sul totale del gruppo (0–1), per quella direzione |
| `share_year` | Anno da cui è presa la quota |

| Gruppo Eurostat | Sedi | Anno delle quote |
|---|---|---|
| Antwerp-Bruges | Antwerpen, Zeebrugge | 2021 |
| HAROPA | Le Havre, Rouen | 2021 |
| Zeeland Seaports | Vlissingen, Terneuzen | 2010 (dato vecchio, poco affidabile) |

- Eurostat pubblicava le sedi separate fino a quell'anno. Da allora dà un solo totale.
- Le quote sono **stime** e variano per direzione: per esempio Rouen pesa il 16% nelle entrate ma il 45% nelle uscite (cereali).
- Ipotesi: dentro ogni direzione, la composizione per paese partner è la stessa per tutte le sedi.
- Le sedi sommano esattamente al totale del gruppo (controllato dallo script).
- Le autorità portuali (Antwerp-Bruges, HAROPA, North Sea Port) non pubblicano i volumi per sede nei documenti consultati, quindi non è stato possibile usarle.

## data/processed/port_coordinates.csv
Posizione dei porti singoli di `port_flows_clean.csv`, creata da `src/build_port_coordinates.py`. Una riga per porto.

| Colonna | Descrizione |
|---|---|
| `port` | Codice Eurostat del porto (chiave per unire a `port_flows.csv`) |
| `port_locode` | Codice UN/LOCODE |
| `port_name` | Nome del porto |
| `country` | Paese del porto |
| `lat`, `lon` | Latitudine e longitudine in gradi decimali (vuote per 2 porti su 480) |
| `coord_source` | `world_port_index`, `unlocode`, `emodnet (<fonte>)` oppure `openstreetmap (<luogo>)` |

Fonti: World Port Index (NGA, copia di datahub.io), UN/LOCODE (UNECE, copia di datahub.io) e, per i porti piccoli
rimasti, EMODnet (livello `portlocations`, basato sul dataset GISCO di Eurostat) e OpenStreetMap (Nominatim).
Le coordinate coprono il 99,4% dei volumi del 2025.
- Le coordinate UN/LOCODE sono approssimate (~1–2 km).
- Le 36 coordinate `emodnet` vengono dal dataset GISCO di Eurostat (livello `portlocations`). Per 5 porti (Norderney, Avedøreværkets Havn, Tunnel Port Rødby, Poros Troizinias, Skopelos) il punto di OpenStreetMap cadeva in paese o in zone non portuali (differenza di 3,7–4,7 km), per Stavros Chalkidikis il porto non aveva altre coordinate (punto confermato da una ricerca indipendente, a circa 10 m), per gli altri 28 la differenza era sotto i 3 km. Per **Avedore Rastofhavn** Eurostat non dà una posizione propria: è usato il punto di Avedøreværkets Havn, nella stessa area portuale (area confermata da una ricerca indipendente, a circa 0,3 km); è un'ipotesi.
- Le 4 coordinate `openstreetmap` (Eolie, Föhr, Playa Blanca, Falconara Marittima) non hanno una fonte ufficiale. Precisione: qualche km.
- **Falconara Marittima** è posizionata sulla zona della raffineria, sulla costa (OpenStreetMap; confermata da una ricerca indipendente, a circa 0,1 km): i terminali veri sono in mare (un'isola artificiale a 3,6 km e una piattaforma a 16 km) e non sono localizzati. Resta un porto separato da Ancona, come in Eurostat (due serie distinte dal 1997). Il punto di EMODnet cade nel comune di Ancona ed è stato scartato.
- **Playa Blanca** è sul terminal dei traghetti (Estación Marítima del Puerto de Playa Blanca, OpenStreetMap). Il punto di EMODnet è un altro porto turistico (Puerto Calero, 13,6 km) ed è stato scartato.
- **Föhr**: Eurostat pubblica solo "Föhr" (l'isola; la voce "Wyk/Föhr" non ha dati). Il punto è sul molo dei traghetti di Wyk: **ipotesi**, perché la merce è soprattutto ro-ro (veicoli sui traghetti) e Wyk è il porto dei traghetti dell'isola.
- **Eolie**: gruppo di isole senza un porto unico. Il punto è Lipari: **ipotesi**, perché la serie di Lipari (1997–2018) continua come "Eolie" dal 2019 con volumi quasi uguali (1.350 contro 1.448 mila tonnellate in entrata).
- Le sei sedi dei gruppi divisi (Antwerpen, Zeebrugge, Le Havre, Rouen, Vlissingen, Terneuzen) hanno la posizione del World Port Index.
- Senza coordinate restano 2 voci, da escludere dalle mappe: la voce riservata dell'Estonia, "Greece (ship to ship transfer)"
  (aggregati senza posizione).

Nota: la Cina compare solo come `CN_X_HK` ("Cina esclusa Hong Kong"), che è classificata come `country`. Hong Kong (`HK`) è un partner a parte.

## data/processed/country_centroids.csv
Un punto di riferimento per ogni paese, per disegnare gli archi sulla mappa. Creato da `src/build_country_centroids.py`.

| Colonna | Descrizione |
|---|---|
| `country` | Codice Eurostat del paese (`EL` = Grecia, `UK` = Regno Unito). Per unirlo ai flussi: `origin`, `destination` o `partner` |
| `country_name` | Nome in inglese |
| `lat`, `lon` | Latitudine e longitudine in gradi decimali |
| `method` | `centroid`, `representative_point` oppure `alias_of_<codice>` |
| `source` | `GISCO` o `Natural Earth` (fonte dei confini da cui è calcolato il punto) |

- Il punto è il centro del **poligono più grande** del paese (la terraferma): niente isole né territori d'oltremare, che sposterebbero il centro (per esempio la Guyana francese per la Francia).
- Se il centro cade fuori dal paese (caso di Norvegia, Croazia, Guyana, Somalia, Vietnam) si usa un punto interno.
- `CN_X_HK` usa il punto della Cina (`alias_of_CN`).
- **Taiwan e Kosovo** non sono nei confini GISCO: i loro punti sono calcolati dai confini di Natural Earth (dominio pubblico), con lo stesso metodo degli altri paesi.
- Restano senza punto `AN` (Antille Olandesi, sciolte), `IO` e `MF`: pesano meno di 0,01% dei volumi dei porti.
- Fonti: © EuroGeographics per i confini amministrativi, tramite Eurostat GISCO; Natural Earth per Taiwan e Kosovo.

## data/processed/port_partner_shares.csv
Per ogni porto, anno e direzione: da quali paesi arriva la merce (`IN`) e verso quali paesi parte (`OUT`), con la quota sul totale del porto. Dati reali di Eurostat, senza stime. Creato da `src/build_port_partner_shares.py`.

| Colonna | Significato |
|---|---|
| `year`, `country`, `port`, `port_locode`, `port_name`, `direction` | Come in `port_flows_clean.csv` |
| `partner` | Paese partner (`UK` = Regno Unito, `EL` = Grecia, `CN_X_HK` = Cina esclusa Hong Kong) oppure `UNK_NSP` (località non specificate) |
| `partner_name` | Nome del partner |
| `partner_kind` | `country` oppure `unknown` |
| `thousand_tonnes` | Tonnellate (migliaia) tra il porto e il partner |
| `port_total` | Totale dichiarato dal porto per quell'anno e direzione |
| `partner_share` | `thousand_tonnes` ÷ `port_total` (da 0 a 1) |
| `split_method`, `share_year` | Non vuote per le sei sedi dei gruppi divisi: la provenienza è quella del gruppo (stessa distribuzione dei partner), non un'informazione propria della sede |

- Le aree costiere (`US_1`, `ES_2` ...) non sono incluse: sono la scomposizione della riga paese e la sommerebbero due volte.
- Tra i partner sconosciuti c'è solo `UNK_NSP`, che include già `UNK`, `AGG_NSP` e `OFF_NSP`.
- Controllo: per ogni porto-anno-direzione la somma di `partner_share` è tra 0,95 e 1,01 per 2.574 combinazioni su 2.611. Le 37 fuori intervallo sono porti piccoli (603 mila tonnellate nel 2025) e dipendono dagli arrotondamenti di Eurostat o da partner mancanti.
- Il partner è un paese, mai un porto.
- Il porto riservato dell'Estonia (`EE_0EE88C`) compare con il 100% di partner `UNK_NSP`: non ha un paese di origine.
- Le sei sedi dei gruppi divisi hanno la stessa distribuzione dei partner del gruppo. Per le analisi sui singoli porti vanno trattate con cautela.

## Attenzione quando si somma
- Le righe `partner_kind = total` sono già la somma degli altri partner. Non sommarle insieme ai singoli partner.
- Le righe `partner_kind = subregion` (per esempio `US_1`, `US_3`) sono la **scomposizione** della riga paese (`US`): la somma delle aree è uguale al paese. Per avere il totale per paese usa solo le righe `country`, oppure solo le aree, mai entrambe.
- Le `subregion` sono parte del loro paese: non sommarle insieme alla riga del paese.
- Per analisi sui singoli porti usare `port_kind = port`.
- Il codice partner `NA` (Namibia) viene letto da pandas come valore mancante: aprire il file con `keep_default_na=False`.
- L'Estonia ha solo una voce aggregata, per riservatezza dei dati.
- **HaminaKotka**: Eurostat unisce Hamina e Kotka (separate fino al 2010) in un'unica voce. Il punto è a Mussalo (EMODnet, dato del porto), il porto principale. Il volume include anche Hamina, a circa 17 km, e non è stato diviso.
