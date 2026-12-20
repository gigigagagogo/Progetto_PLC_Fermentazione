# T7 – OPC UA: risultati

**Data:** 14/12/2026.

**Ambiente:**
- S7-PLCSIM Advanced V3.0, istanza „Fermentatore" (192.168.0.1) in RUN, CPU 1512C-1 PN;
- programma finale, nessuna modifica al codice;
- server OPC UA della CPU configurato come nella relazione (`Relazione/main.pdf`, sezione 10): la configurazione non è stata modificata e la verifica di coerenza non è stata ripetuta.

**Client:** script Python `t7_client.py` (libreria asyncua).
- Endpoint `opc.tcp://192.168.0.1:4840`, policy None, utente anonimo.
- Lo script non usa né salva certificati, chiavi private o password.
- Il comando dalla cartella `Prove_finali/T7` è `python -I t7_client.py . 20`: il secondo argomento è l'attesa in CARICO dopo la scrittura di RecipeID = 1, in secondi.
- I comandi sono impulsi OPC UA: TRUE, 0,5 s di attesa, poi FALSE.

**Preparazione da TIA:**
- `DI.Consenso_Serbatoio` = TRUE dalla tabella di controllo, insieme a `Consenso_Carico` = TRUE e `Consenso_Trasferimento` = FALSE;
- impianto azzerato con `DB_Comandi.ResetImpianto`: tino vuoto, STANDBY.

**Registrazione:** il client registra i 31 tag di DB_OPCUA ogni 1 s in `T7_log.csv`.

**Esito: superata.** Tutti i risultati attesi sono stati osservati.

## Passi

| Tempo reale | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 18:27:49 | Connessione None / anonimo | Connessione accettata | Connesso | OK |
| 18:27:49 | Browse di Objects › PLC_1 | Visibile solo DB_OPCUA | In DataBlocksGlobal c'è solo DB_OPCUA (più l'icona). DataBlocksInstance, Inputs, Outputs, Memory, Timers e Counters sono vuote | OK |
| 18:27:49 | Lettura di `ns=3;s="DB_Process"."DI"."Consenso_Serbatoio"` | Errore | Rifiutata: BadNodeIdUnknown (il nodo non esiste nel server) | OK |
| 18:27:49 | Lettura di UserAccessLevel dei 31 tag | 24 sola lettura, 7 scrivibili | 24 tag con UserAccessLevel = 1 (CurrentRead): Process, Control, Batch, Status, Alarms. 7 tag con UserAccessLevel = 3 (CurrentRead + CurrentWrite): Commands.Start, Stop, Ack, Reset, ReqAuto, ReqMan, RecipeID. Elenco in `T7_letture.csv` | OK |
| 18:27:49 | Scrittura 99.0 su Process.T_Fermenter | BadNotWritable | Rifiutata: BadNotWritable | OK |
| 18:27:52 | Commands.RecipeID = 0 in STANDBY | Accettato | Scritto. Log: Batch.RecipeID = 0 | OK |
| 18:27:54 | Impulso Commands.ReqAuto | Status.Mode = 1 | Mode 3 → 1 | OK |
| 18:27:57 | Impulso Commands.Start | Batch.PhaseID = 1 (CARICO) | PhaseID 0 → 1; il livello sale di circa 5 % al secondo | OK |
| 18:27:59 | Commands.RecipeID = 1 durante CARICO | Ignorato: DB_Recipe.SelectedID resta 0 | Commands.RecipeID = 1 per 20 s. In tabella di controllo DB_Recipe.SelectedID = 0 (screenshot). Batch.RecipeID = 0 per tutto il log. Livello 80 % a 18:28:13 | OK |
| 18:28:19 | Impulso Commands.Stop | Mode = 3, PhaseID = 5 | Mode 1 → 3 a 18:28:19, PhaseID 1 → 5 a 18:28:20 | OK |
| 18:28:24 | Impulso Commands.Reset | PhaseID = 0 (STANDBY) | PhaseID 5 → 0, pompa del glicole spenta | OK |
| 18:28:24 | Commands.RecipeID = 0 | Valore iniziale ripristinato | Scritto | OK |

Alla fine della prova l'impianto resta in STOP (Mode 3) e in STANDBY (PhaseID 0), come previsto dalla sequenza.

**Note sull'esecuzione:**
- Una prima esecuzione dello script si è fermata dopo la lettura rifiutata, per un errore nello script stesso: il nome del codice di stato era letto con un metodo che asyncua non ha. A quel punto non era stato inviato nessun comando. Lo script è stato corretto.
- Una seconda esecuzione completa (18:26:51–18:27:16) ha dato gli stessi risultati, con 5 s di attesa in CARICO.
- La prova è stata poi ripetuta con 20 s di attesa in CARICO, per avere il tempo di fare lo screenshot della tabella. I file di questa cartella sono di quest'ultima esecuzione.

## File

| File | Contenuto |
|---|---|
| `t7_client.py` | Client usato per la prova. Non contiene credenziali. |
| `T7_console.txt` | Uscita completa del client. |
| `T7_eventi.txt` | Eventi della prova con ora e tempo dall'avvio. |
| `T7_browse.txt` | Risultato del browse. |
| `T7_letture.csv` | I 31 tag con valore, UserAccessLevel e scrivibilità. |
| `T7_log.csv` | I 31 tag ogni 1 s durante la sequenza di comandi. |

## Screenshot

| File | Didascalia |
|---|---|
| `T7_PLCSIM_RUN.png` | Pannello di S7-PLCSIM Advanced V3.0: l'istanza „Fermentatore" (192.168.0.1) è attiva e in RUN. |
| `T7_browse.png` | Uscita del client, browse di PLC_1. Tra i blocchi dati globali è visibile solo DB_OPCUA; le altre cartelle contengono solo l'icona. |
| `T7_lettura_scrittura_comandi.png` | Uscita completa del client. Lettura di DB_Process rifiutata (BadNodeIdUnknown); 24 tag in sola lettura e 7 scrivibili; scrittura su Process.T_Fermenter rifiutata (BadNotWritable); poi la sequenza dei comandi. |
| `T7_tabella_RecipeID_CARICO.png` | Tabella di controllo di TIA durante il CARICO. PhaseID = 1, DB_OPCUA.Commands.RecipeID = 1 scritto dal client, DB_Recipe.SelectedID = 0: il cambio di ricetta durante il lotto è ignorato. |
