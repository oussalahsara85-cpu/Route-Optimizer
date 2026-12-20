# Metodo: stima del porto di destinazione

**Stato: proposta, non ancora implementata.** Questo foglio spiega il ragionamento, con un esempio calcolato sui dati reali del 2025, per decidere insieme se ne vale la pena. Tutti i numeri dell'esempio vengono da `data/processed/port_flows_clean.csv`.

> **Correzione (20 dicembre 2026).** Nella prima versione di questo foglio avevo sommato la riga del paese e le sue aree costiere (per esempio `ES` ed `ES_1`, `ES_2`), che sono due livelli dello stesso flusso: i volumi di partenza risultavano raddoppiati e il controllo di coerenza sbagliato. I numeri qui sotto sono ricalcolati contando ogni flusso una sola volta.

## 1. Il problema
Eurostat ci dice, per ogni porto, quante tonnellate escono o entrano da un **paese** (o da un'area costiera). Non ci dice verso quale **porto**. Quindi "Rotterdam → Valencia" non esiste in nessun dato aperto che abbiamo trovato.

Il metodo non scopre il dato mancante. Calcola una **probabilità**: dato che la merce di Rotterdam va in Spagna, quanto è probabile che sbarchi in ciascun porto spagnolo.

## 2. Che dati usiamo (tutti reali)
Per ogni coppia di paesi A → B abbiamo due informazioni indipendenti:
- **Lato partenza:** quante tonnellate esce da ogni porto di A verso B (dichiarato dai porti di A).
- **Lato arrivo:** quante tonnellate entra in ogni porto di B da A (dichiarato dai porti di B).

Sono due tabelle di totali ("marginali"). Mancano le coppie di porti, che sono l'interno della tabella.

## 3. La formula
Per un porto di partenza *i* in A e un porto di arrivo *j* in B:

> **P(j | i, A→B) = tonnellate che entrano in *j* da A ÷ tonnellate che entrano in B da A**

La stima delle tonnellate della coppia è: `tonnellate che escono da i verso B × P(j | i, A→B)`.

In parole: ogni porto di partenza distribuisce la sua merce tra i porti di arrivo **in proporzione a quanto ciascuno riceve** da quel paese.

Perché questa formula e non un'altra: è l'unica che non aggiunge informazioni oltre ai dati (principio di massima entropia, o "indipendenza"). Se non sappiamo altro, è la scelta più neutra. Rispetta sempre i totali: la somma delle stime di un porto di partenza dà esattamente quanto dichiara quel porto.

## 4. Esempio reale: Paesi Bassi → Spagna (2025, tutte le merci)
**Lato partenza.** I porti olandesi dichiarano di spedire verso la Spagna 3.736 mila tonnellate. Rotterdam ne spedisce 2.158, Amsterdam 1.025, Vlissingen 195, Terneuzen 164.

**Lato arrivo.** I porti spagnoli dichiarano di ricevere dai Paesi Bassi 7.551 mila tonnellate, distribuite su 27 porti:

| Porto spagnolo | Tonnellate in arrivo (mila) | Quota | Stima da Rotterdam (mila t) |
|---|--:|--:|--:|
| Algeciras | 1.751 | 23,2% | ~500 |
| Bilbao | 1.104 | 14,6% | ~316 |
| Pasajes | 741 | 9,8% | ~212 |
| Huelva | 640 | 8,5% | ~183 |
| Valencia | 501 | 6,6% | ~143 |
| Las Palmas | 385 | 5,1% | ~110 |
| Barcellona | 333 | 4,4% | ~95 |
| Tarragona | 325 | 4,3% | ~93 |

(Gli altri 19 porti si dividono il restante 23,5%.)

**Come leggerlo:** "Delle 2.158 mila tonnellate che Rotterdam manda in Spagna, la stima è che circa 500 mila arrivino ad Algeciras". Non è un'osservazione: è la quota di Algeciras applicata al flusso di Rotterdam.

**Attenzione:** in questa coppia i due lati **non coincidono**. La Spagna dichiara quasi il doppio di quello che i Paesi Bassi dichiarano di spedire (7.551 contro 3.736). Le quote tra i porti spagnoli restano valide come distribuzione, ma i volumi assoluti dipendono dal lato scelto. La causa non è verificata.

## 5. Le ipotesi (e dove possono essere sbagliate)
1. **Ogni porto di partenza si distribuisce come gli altri.** Rotterdam e Terneuzen avrebbero la stessa distribuzione verso la Spagna. In realtà dipende dal tipo di merce: i prodotti petroliferi vanno dove ci sono depositi o raffinerie, i container dove ci sono terminal. Il modello favorisce sempre i porti grandi.
2. **La distanza non conta.** Un porto vicino e uno lontano hanno la stessa probabilità a parità di volume.
3. **I due lati misurano lo stesso flusso.** Vedi il controllo di coerenza qui sotto: non sempre è vero.
4. **Un solo anno.** Le quote cambiano da un anno all'altro.

## 6. Quanto è veritiero: cosa possiamo e non possiamo controllare
**Non possiamo confrontare le stime con i dati reali delle coppie di porti**, perché non esistono. Nessun test dirà "la stima è corretta al X%".

**Controllo di coerenza tra i due lati** (dati 2025, 362 coppie di paesi con entrambi i lati dichiarati):
- Su tutte le coppie con almeno 1.000 mila tonnellate in partenza (110): la mediana del rapporto arrivo/partenza è 1,04 e il 50% centrale va da 0,95 a 1,25. Il **56%** delle coppie è entro ±20%, il 43% entro ±10%.
- Somma delle 362 coppie: 602.309 in partenza contro 668.799 in arrivo, cioè l'arrivo è più alto dell'11%.
- Caso Paesi Bassi → Spagna: 3.736 contro 7.551, rapporto di circa 2. È uno dei casi di forte disaccordo.

**Cosa significa:** per più della metà delle coppie grandi i due lati si accordano abbastanza, ma restano casi di forte disaccordo. Le cause non le ho verificate. Ipotesi da controllare: merce in transito o trasbordata, differenze nelle regole di dichiarazione, anni di competenza diversi. Finché non sono chiarite, le stime per le coppie con forte disaccordo sono meno affidabili.

## 7. Come ridurre l'incertezza (con dati reali)
1. **Per tipo di merce.** Eurostat divide i flussi per categoria (per esempio container, rinfuse liquide, rinfuse solide). Finora abbiamo scaricato solo il totale. Stimare per categoria evita gli errori più evidenti (ipotesi 1). Richiede un nuovo download, da fare e verificare.
2. **Più anni.** Si usa la media di più anni per le quote, e si mostra la variazione tra anni come misura dell'incertezza.
3. **Intervallo di confidenza.** Invece di un solo numero, mostrare minimo e massimo tra le varianti (totale contro per categoria, anni diversi). Se le varianti danno risultati molto diversi, la stima è debole per quella coppia.
4. **Mostrare solo le stime solide.** Per esempio solo le coppie dove i due lati concordano entro ±20% e dove le varianti si somigliano.

## 8. Come lo mostreremmo
- **Kepler.gl:** livello separato, con nome "Stima della destinazione" e legenda chiara. Mai mescolato ai flussi osservati.
- **README:** formula, ipotesi e limiti, come in questo foglio.
- **Etichette:** ogni valore dichiarato come "stima".

## 9. Criteri per decidere se ne vale la pena
Il metodo vale la pena se, dopo la versione per tipo di merce:
- le coppie principali mostrano risultati stabili tra anni e varianti;
- i due lati concordano per la maggior parte del volume (non solo per il 27% delle coppie);
- il risultato è abbastanza diverso da una semplice mappa porto → paese da aggiungere qualcosa.

Non vale la pena se le stime cambiano molto da una variante all'altra, o se ogni porto di partenza finisce con la stessa distribuzione: in quel caso non aggiunge informazione e la mappa porto → area costiera è più onesta.

## 10. Come spiegarlo in un colloquio (versione breve)
"Eurostat non pubblica le coppie di porti. Per ogni coppia di paesi conosco quanto esce da ogni porto di partenza e quanto entra in ogni porto di arrivo. Ho stimato la probabilità di destinazione distribuendo i flussi in proporzione alle quote di arrivo, e ho dichiarato i limiti: è una stima, ho verificato la coerenza tra i due lati e ho mostrato dove non coincidono."

## 11. Cosa non ho ancora fatto
- Non ho scritto codice né aggiunto file di dati.
- Non ho scaricato le categorie di merce.
- Non ho capito perché i due lati non coincidono per molte coppie.
