# Istruzioni per Claude – Route Optimizer

Progetto di portfolio di analisi dati logistici (Python, Kepler.gl, Power BI). Rispondi in italiano.

## Principi di lavoro
Ispirati alle osservazioni di Andrej Karpathy sugli errori dell'IA nel codice, nella sintesi di
[forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills) (licenza MIT).

1. **Pensa prima di scrivere codice.**
   Dichiara le ipotesi. Se la richiesta ha più interpretazioni, mostrale e chiedi, invece di scegliere in silenzio.
   Se qualcosa non è chiaro o non è verificabile, dillo.
2. **Semplicità prima di tutto.**
   Scrivi il codice minimo che risolve il problema. Niente funzionalità, parametri o astrazioni non richiesti.
   Se la soluzione sembra troppo complessa, semplificala.
3. **Modifiche mirate.**
   Tocca solo ciò che serve alla richiesta. Non riformattare, non rinominare e non cancellare codice che
   non hai capito. Se noti altri problemi, segnalali senza correggerli.
4. **Lavora per obiettivi verificabili.**
   Prima di iniziare definisci come si capisce che è fatto (un controllo, un test, un numero atteso).
   Poi esegui e verifica, e riferisci anche i fallimenti.

## Regole del progetto
- **Solo dati reali.** Niente dati simulati o inventati nelle analisi. Se una fonte non ha un'informazione
  (per esempio ritardi o costi), dichiaralo, senza riempire il vuoto.
- **Ogni fonte va citata** nel README, con il limite dei dati e la licenza, controllata prima dell'uso.
- **Python:** usa l'ambiente `.venv` (`.\.venv\Scripts\python.exe`). Dipendenze in `requirements.txt`.
- **Dati scaricati** in `data/raw/`, dati puliti in `data/processed/`, script in `src/`. Gli script devono
  essere riproducibili: chi li lancia ottiene gli stessi file.
- Prima di usare un dataset, mostra le colonne reali, i valori mancanti e i controlli di qualità.
  Attenzione ai codici paese come `NA` (Namibia), che pandas legge come vuoto: usa `keep_default_na=False`.

## Git e GitHub
- Fai commit o push **solo se te lo chiedo**, e chiedimi conferma prima di ogni `git push`.
- Identità dei commit: usa solo quella già configurata nel repository (indirizzo `noreply` di GitHub).
  Non scrivere nome ed email personali in file o commit.
- Un commit per ogni passo concluso della [ROADMAP](ROADMAP.md), con messaggio breve e chiaro.
- Non committare file sensibili (`.env`, credenziali) né file molto grandi senza chiedere.

## Stile del codice
- Nomi chiari che dicono cosa fanno. Funzioni piccole con un solo compito.
- Costanti con nome al posto dei numeri sparsi nel codice.
- Commenti che spiegano il perché, non il cosa.
