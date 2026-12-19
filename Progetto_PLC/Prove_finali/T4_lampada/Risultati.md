# T4 – Verifica della lampada dopo la correzione del lampeggio

## Perché questa prova
Nelle prove T1–T7 (14/12/2026) la lampada non era tra i segnali registrati.
Nelle schermate della T4 (`T4a_01_allarme6_errore20.png`, `T4b_01a_errore40_tabella.png`)
con l'allarme 6 nuovo si vede `Allarmi.Sirena` TRUE e `Allarmi.Lampada` FALSE: la lampada non lampeggiava.

Causa, in `FB_Alarms`: il TON del lampeggio si riavviava da solo con `IN := NOT #tonLampeggio.Q`.
Sulla S7-1500 l'uscita Q di un timer IEC si aggiorna anche quando viene letta. Nel ciclo in cui
il tempo scadeva, la lettura per calcolare IN trovava Q = TRUE, la chiamata con IN = FALSE
azzerava il timer e l'IF trovava Q = FALSE. `memLampeggio` non cambiava mai.
Effetto: con un allarme nuovo lampada spenta e sirena accesa; dopo l'ACK lampada fissa.

Correzione (solo codice, interfaccia invariata, caricamento senza reinizializzazione):
```
// Lampeggio: TON da 500 ms; a ogni scatto inverto memLampeggio e riarmo il TON con IN = FALSE
#tonLampeggio(IN := TRUE,       // IN := NOT .Q non va: sulla S7-1500 leggere .Q aggiorna il timer
              PT := T#500ms);
IF #tonLampeggio.Q THEN
    #memLampeggio := NOT #memLampeggio;
    #tonLampeggio(IN := FALSE,
                  PT := T#500ms);
END_IF;
```
La prova è stata eseguita con le stesse istruzioni, ma con un commento di quattro righe sopra il blocco.
Dopo la prova il commento è stato accorciato (una riga e una nota a fine riga) e una riga vuota è stata tolta.
Così le righe successive di `08_FB_Alarms.scl` non si spostano: `#Lampada` resta alla riga 288 e `#Sirena` alla 291, come nella slide 12 della presentazione.
Il blocco è stato ricaricato (0 errori, senza reinizializzazione) e controllato online: l'IF del lampeggio diventa TRUE e `memLampeggio` passa da TRUE a FALSE.
`Allarmi.Lampada` è usata solo nell'OB30 (`DO.AlarmLamp`), quindi le altre prove non sono state ripetute.
Archivio del progetto prima della modifica: `Progetto_PLC_prima_fix_lampada.zap16` (fuori dal repository).

## Ambiente
- CPU: 1512C-1 PN (FW V2.8), codice finale con la correzione di `FB_Alarms`
- Simulatore: S7-PLCSIM Advanced V3.0, istanza "Fermentatore" (192.168.0.1)
- Data: 19/12/2026, registrazione avviata alle 20:40:38 (ora del PC)
- ScalaTempo 100. Trace "T4_lampada" nell'OB30 a ogni ciclo (0,1 s reali), 1760 campioni (176,0 s)
- Segnali: Seq.PhaseID, GuastoPompa, CoolingPump_Fbk, CodiceAllarme, Seq.ErrorCode, Commands.Ack,
  Commands.Reset, Allarmi.Sirena, Allarmi.Lampada, DO.AlarmLamp, DO.AlarmHorn
- Start e InoculoRichiesta non sono nel Trace: si vedono dai cambi di PhaseID

## Passi e risultati
| t reale (Trace) | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 0,0 s | allarme 6 di una prova precedente ancora attivo e non riconosciuto | sirena accesa, lampada lampeggiante | PhaseID 5, CodiceAllarme 6, ErrorCode 20, Sirena TRUE, Lampada lampeggiante dalla prima accensione a 0,2 s | OK |
| 17,9 s | impulso Ack | sirena spenta, lampada fissa | Sirena FALSE e Lampada fissa TRUE a 18,0 s | OK |
| 41,3 s | GuastoPompa FALSE (riparazione) | allarme memorizzato fino al Reset | CoolingPump_Fbk TRUE, CodiceAllarme ancora 6, Lampada fissa | OK |
| 46,5 s | impulso Reset | allarme cancellato, lampada spenta, STANDBY | CodiceAllarme 0 e Lampada FALSE a 46,6 s, PhaseID 0 a 46,7 s; ErrorCode resta 20 fino al prossimo Start | OK |
| 70,2 s | impulso Start | CARICO | PhaseID 1, ErrorCode 0 | OK |
| 85,2 s | impulso InoculoRichiesta | FERM | PhaseID 2 | OK |
| 102,1 s | GuastoPompa TRUE | allarme 6 dopo 5 s, ERRORE 20, sirena accesa, lampada lampeggiante | CoolingPump_Fbk FALSE; CodiceAllarme 6 e Sirena TRUE a 107,1 s; PhaseID 5 ed ErrorCode 20 a 107,2 s; Lampada lampeggiante dalla prima accensione a 107,4 s | OK |
| 133,4 s | impulso Ack | sirena spenta, lampada fissa | Sirena FALSE e Lampada fissa TRUE a 133,5 s | OK |
| 140,8 s | GuastoPompa FALSE (riparazione) | – | CoolingPump_Fbk TRUE | OK |
| 146,0 s | impulso Reset | allarme cancellato, lampada spenta, STANDBY | CodiceAllarme 0 e Lampada FALSE a 146,1 s, PhaseID 0 a 146,2 s | OK |

## Valori misurati
- Lampeggio: 72 semiperiodi completi nei due tratti (0,2–18,0 s e 107,4–133,5 s): 70 da 0,6 s e 2 da 0,7 s.
  Periodo 1,2 s: 500 ms del TON più un ciclo dell'OB30 (100 ms) per il riarmo.
- `DO.AlarmLamp` uguale a `Allarmi.Lampada` e `DO.AlarmHorn` uguale a `Allarmi.Sirena` in tutti i 1760 campioni.
- Ritardo dell'allarme 6: 5,0 s (102,1 s → 107,1 s), uguale alla T4.
- Intervallo tra i campioni: 0,099–0,101 s.

## Esito
Superata: con un allarme nuovo la lampada lampeggia, dopo l'ACK resta fissa, dopo il Reset si spegne.

## File
- `T4_lampada.csv` – misura esportata da TIA (Traces → Measurements → T4_lampada)
- `T4_lampada.ttrecx` – stessa misura, formato TIA
- `T4_lampada_trace.png` – diagramma del Trace in TIA
- Grafici della relazione: `Relazione/figure/T4_lampada.pdf`, `Relazione/figure/T4_lampada_dettaglio.pdf`
