# T4 – Guasto della refrigerazione (progetto finale)

## Ambiente
- CPU: 1512C-1 PN (FW V2.8), codice finale (commit cedc188)
- Simulatore: S7-PLCSIM Advanced V3.0, accesso "PLCSIM" (Softbus)
- Data: 14/12/2026, prova eseguita tra le 20:56 e le 21:04 (ora del PC)
- ScalaTempo 100. Trace nell'OB30 a ogni ciclo (0,1 s reali)
- Tabella: `Test_T4.xml` (quella di Test_Davide più Durata_Finale, Seq.Mode, PhaseProgress, OutletValveCmd, DisponibileTrasferimento, ProcessoCompletato, Commands.RecipeID)
- Trace: PhaseID, T_Fermenter, SetPointAttuale, Valve_CoolingCmd, CoolingPumpCmd, CoolingPump_Fbk, GuastoPompa, CodiceAllarme, ErrorCode, OutletValveCmd, Level, AL_PompaGlicole, DisponibileTrasferimento

## T4a – Guasto pompa in FERM
| t reale (Trace) | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 0,0 s | lotto ALE in FERM a 20 °C (dalla T2) | – | PhaseID 2, pompa accesa e confermata | – |
| 13,6 s | GuastoPompa TRUE | conferma pompa persa | CoolingPump_Fbk FALSE, il PID apre la valvola | OK |
| 18,6 s | – | allarme 6 | AL_PompaGlicole TRUE, CodiceAllarme 6 | OK |
| 18,7 s | – | ERRORE con ErrorCode 20 | PhaseID 5, ErrorCode 20 | OK |
| 33,9 s | GuastoPompa FALSE (riparazione) | allarme memorizzato fino all'Ack | conferma tornata, AL_PompaGlicole ancora TRUE | OK |
| 39,4 s | impulso Ack, poi UN SOLO impulso Reset | allarme tacitato, STANDBY | CodiceAllarme 0 a 39,4 s, PhaseID 0 a 39,5 s, pompa spenta | OK |

Ritardo dell'allarme 6: 5,0 s reali tra la perdita della conferma (13,6 s) e l'allarme (18,6 s). Il passaggio in ERRORE avviene nel ciclo successivo (+0,1 s). Durante il guasto il mosto è salito da 20,0 a 21,2 °C.

## T4b – Guasto pompa in FINE con scarico in corso
Ricetta accorciata (Durata_Ferm 7200 s, Durata_Finale 3600 s), lotto con il tino ancora pieno.

| t reale (Trace) | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 70,9 s | impulso Start | CARICO | PhaseID 1 (tino già all'80 %) | OK |
| 78,3 s | impulso InoculoRichiesta | FERM | PhaseID 2 | OK |
| 150,3 s | – | FINALE | PhaseID 3 | OK |
| 312,6 s | – | FINE, birra disponibile | PhaseID 4, DisponibileTrasferimento TRUE | OK |
| 332,9 s | Consenso_Trasferimento TRUE | scarico aperto | OutletValveCmd TRUE, livello in discesa | OK |
| 334,1 s | GuastoPompa TRUE con livello al 74 % | allarme 6 | AL_PompaGlicole TRUE e CodiceAllarme 6 a 339,1 s | OK |
| 339,2 s | – | ERRORE con ErrorCode 40, scarico chiuso, DisponibileTrasferimento e ProcessoCompletato FALSE | PhaseID 5, ErrorCode 40, OutletValveCmd FALSE, DisponibileTrasferimento FALSE, ProcessoCompletato FALSE, livello fermo al 48,5 % | OK |
| 395,1 s | GuastoPompa FALSE, Consenso_Trasferimento FALSE | – | conferma pompa tornata | OK |
| 400,9 s | impulso Ack, poi impulso Reset | STANDBY | CodiceAllarme 0 a 400,9 s, PhaseID 0 a 401,0 s | OK |

Ritardo dell'allarme 6: 5,0 s reali, uguale alla T4a. Lo scarico si chiude nello stesso ciclo in cui la sequenza va in ERRORE.

## Valori misurati
| Grandezza | T4a | T4b |
|---|---|---|
| Ritardo allarme 6 (dalla perdita della conferma) | 5,0 s reali | 5,0 s reali |
| ErrorCode | 20 | 40 |
| Fase al guasto | FERM | FINE con scarico aperto |
| Livello al momento dell'ERRORE | 80 % | 48,5 % (scarico fermato) |
| Reset necessari per tornare in STANDBY | 1 | 1 (dopo l'Ack) |

## Screenshot
| File | Didascalia |
|---|---|
| T4a_01_allarme6_errore20.png | T4a: GuastoPompa TRUE in FERM, allarme 6, ERRORE con ErrorCode 20 |
| T4a_02_dopo_reset.png | T4a: dopo riparazione, Ack e un solo Reset, sequenza in STANDBY |
| T4b_01a_errore40_tabella.png | T4b: guasto in FINE durante lo scarico, ERRORE con ErrorCode 40, livello fermo al 48,5 % |
| T4b_01b_scarico_chiuso.png | T4b: OutletValveCmd, DisponibileTrasferimento e ProcessoCompletato FALSE |
| T4b_02_dopo_reset.png | T4b: dopo riparazione, Ack e Reset, sequenza in STANDBY |
| T4_03_trace.png | Trace T4: T4a e T4b nella stessa registrazione |

## File
- `T4_trace.csv`, `T4_trace.ttrecx`: misura (in TIA: Traces > Misure > Trace_T4)
- `Test_T4.xml`: tabella di controllo

## Anomalie e note
- Nessun risultato diverso dall'atteso.
- ErrorCode resta al valore dell'ultimo errore (20 o 40) anche in STANDBY, finché non parte un nuovo lotto. Si azzera al successivo Start (70,9 s).
- Errore di manovra mio durante il ripristino della T4b, quando la tabella era scorsa di una riga: alcuni comandi sono finiti sulle righe vicine. In ordine:
  - Consenso_Serbatoio è stato scritto a FALSE e poi rimesso a TRUE.
  - Recipes[0].Durata_Ferm è stato scritto a 0 (rimesso a 86400 per la T5).
  - È partito un impulso Reset mentre il guasto era ancora attivo. Non ha avuto effetto: la sequenza è rimasta in ERRORE, come si vede nel Trace.
  - Lo STANDBY è arrivato solo con Ack e Reset dopo la riparazione.
