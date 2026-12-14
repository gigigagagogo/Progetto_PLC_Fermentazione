# T5 – Guasto dei sensori (progetto finale)

## Ambiente
- CPU: 1512C-1 PN (FW V2.8), codice finale (commit cedc188)
- Simulatore: S7-PLCSIM Advanced V3.0, accesso "PLCSIM" (Softbus)
- Data: 14/12/2026, prova eseguita tra le 21:06 e le 21:11 (ora del PC)
- ScalaTempo 100. Trace nell'OB30 a ogni ciclo (0,1 s reali)
- Ricetta ALE con Recipes[0].Durata_Ferm 86400 s. Dopo ogni Start: Active.RampaMax = 0 e impulso di inoculo
- Tabella: `Test_T5.xml` (quella di Test_Davide più Active.RampaMax, Durata_Ferm, Seq.Mode, ReqMan, Man.VentValve, Consenso_Trasferimento, SfiatoForzato, PressioneHigh, PressioneHighHigh, VentValveCmd, AL_PressioneHigh, AL_PressioneHighHigh, Commands.RecipeID)
- Trace: PhaseID, T_Fermenter, T_Mosto, UscitaValvola_pct, ControlloSospeso, EmergenzaRaffreddamento, CodiceAllarme, ErrorCode, P_Fermenter, SfiatoForzato, VentValveCmd, PressioneHigh, PressioneHighHigh, AL_sensorePressione, AL_Sensore, Seq.Mode

## Passi
Tempi reali dal Trace (`T5_trace.csv`).

| t reale | Parte | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|---|
| 20,3 s / 32,5 s | – | Start, RampaMax 0, inoculo | CARICO, poi FERM | PhaseID 1, poi 2 | OK |
| 42,8 s | T5a | GuastoSensoreT TRUE (ValoreGuastoT 150) | nello stesso ciclo ControlloSospeso TRUE, valvola ferma, nessuna emergenza | ControlloSospeso TRUE a 42,8 s, valvola ferma all'1,19 %, EmergenzaRaffreddamento FALSE | OK |
| 44,8 s | T5a | – | dopo 2 s allarme 2 | AL_Sensore TRUE, CodiceAllarme 2 | OK |
| 44,9 s | T5a | – | ERRORE con ErrorCode 20 | PhaseID 5, ErrorCode 20; T_Mosto vero 19,99–20,00 °C per tutto il guasto | OK |
| 63,2 s | T5a | guasto tolto, Ack, un solo Reset | STANDBY | allarme 0 a 63,2 s, PhaseID 0 a 63,3 s | OK |
| 71,3 s | T5b | Start | CARICO | PhaseID 1 | OK |
| 75,4 s | T5b | GuastoSensoreP TRUE (ValoreGuastoP 5,0) | nello stesso ciclo SfiatoForzato e VentValveCmd TRUE, High e HighHigh FALSE | SfiatoForzato TRUE, VentValveCmd TRUE, PressioneHigh e PressioneHighHigh FALSE, AL_PressioneHigh/HighHigh FALSE | OK |
| 77,4 s | T5b | – | dopo 2 s allarme 9 | AL_sensorePressione TRUE, CodiceAllarme 9 | OK |
| 77,5 s | T5b | – | ERRORE con ErrorCode 10 | PhaseID 5, ErrorCode 10 | OK |
| 104,2 s | T5b | guasto tolto, Ack, un solo Reset | STANDBY, sfiato chiuso | PhaseID 0, SfiatoForzato e VentValveCmd FALSE a 104,3 s | OK |
| 116,1 s / 123,6 s | T5c | Start, RampaMax 0, inoculo | FERM | PhaseID 2 | OK |
| 135,0 s | T5c | ValoreGuastoP −1,0, GuastoSensoreP TRUE | sfiato aperto anche con lettura bassa | SfiatoForzato e VentValveCmd TRUE nello stesso ciclo | OK |
| 137,0 s | T5c | – | dopo 2 s allarme 9 | CodiceAllarme 9 | OK |
| 137,1 s | T5c | – | ERRORE 20 | PhaseID 5, ErrorCode 20 | OK |
| 166,4 s | T5c | guasto tolto, Ack, Reset | STANDBY | PhaseID 0 a 166,5 s, sfiato chiuso | OK |
| 169,6 s / 177,2 s | T5d | Start, RampaMax 0, inoculo | FERM | PhaseID 2 | OK |
| 185,4 s | T5d | impulso ReqMan, Man.VentValve FALSE | MAN, sfiato chiuso | Mode 2, VentValveCmd FALSE | OK |
| 196,2 s | T5d | GuastoSensoreP TRUE (−1,0) | sfiato aperto anche in MAN | SfiatoForzato e VentValveCmd TRUE nello stesso ciclo | OK |
| 198,2 s | T5d | – | allarme 9 dopo 2 s | CodiceAllarme 9 | OK |
| 198,3 s | T5d | – | ERRORE 20 | PhaseID 5, ErrorCode 20 (Mode resta 2) | OK |
| 216,8 s | T5d | guasto tolto SENZA Reset | sfiato aperto finché l'allarme 9 è memorizzato | P di nuovo reale (0,00 bar), AL_sensorePressione ancora TRUE, SfiatoForzato e VentValveCmd ancora TRUE per 20,3 s fino al Reset | OK |
| 237,1 s | T5d | Ack e Reset | sfiato segue Man.VentValve | allarme 0 a 237,1 s; a 237,2 s PhaseID 0, SfiatoForzato FALSE, VentValveCmd FALSE (= Man.VentValve) | OK |
| fine | – | ValoreGuastoP rimesso a 5,0 | – | ValoreGuastoP 5,0 | OK |

## Valori misurati
| Grandezza | T5a | T5b | T5c | T5d |
|---|---|---|---|---|
| Fase al guasto | FERM | CARICO | FERM | FERM in MAN |
| Reazione nello stesso ciclo | ControlloSospeso TRUE | SfiatoForzato, sfiato aperto | SfiatoForzato, sfiato aperto | SfiatoForzato, sfiato aperto |
| Ritardo allarme | 2,0 s reali (allarme 2) | 2,0 s reali (allarme 9) | 2,0 s reali (allarme 9) | 2,0 s reali (allarme 9) |
| ErrorCode | 20 | 10 | 20 | 20 |
| Valvola glicole durante il guasto | ferma all'1,19 % | 1,19–1,21 % (PID attivo) | 1,18 % | 1,18 % |
| Allarmi 4 e 5 (pressione High/HighHigh) | – | mai attivi | mai attivi | mai attivi |
| T mosto vera durante il guasto | 19,99–20,00 °C | – | – | – |

## Screenshot
| File | Didascalia |
|---|---|
| T5a_01_sensoreT_allarme2.png | T5a: sensore T guasto (150 °C) in FERM, PID congelato, allarme 2, ERRORE 20, mosto vero a 20 °C |
| T5b_01a_sensoreP_alto_allarme9.png | T5b: sensore P letto a 5 bar in CARICO, allarme 9, ERRORE con ErrorCode 10 |
| T5b_01b_sfiato_forzato.png | T5b: SfiatoForzato e VentValveCmd TRUE, PressioneHigh e HighHigh FALSE |
| T5c_01a_sensoreP_basso_allarme9.png | T5c: sensore P letto a −1 bar in FERM, allarme 9, ERRORE 20 |
| T5c_01b_sfiato_aperto.png | T5c: sfiato aperto anche con la lettura bassa |
| T5d_01a_MAN_sensoreP_allarme9.png | T5d: in MAN con Man.VentValve FALSE, sensore P guasto, allarme 9, ERRORE 20 |
| T5d_01b_MAN_sfiato_forzato.png | T5d: sfiato aperto in MAN nonostante Man.VentValve FALSE |
| T5d_02_guasto_tolto_sfiato_aperto.png | T5d: guasto tolto senza Reset, allarme 9 memorizzato e sfiato ancora aperto |
| T5d_03_dopo_ack_reset.png | T5d: dopo Ack e Reset lo sfiato segue di nuovo Man.VentValve (chiuso) |
| T5_05_trace.png | Trace T5: le quattro parti nella stessa registrazione |

## File
- `T5_trace.csv`, `T5_trace.ttrecx`: misura (in TIA: Traces > Misure > Trace_T5)
- `Test_T5.xml`: tabella di controllo

## Anomalie e note
- Nessun risultato diverso dall'atteso.
- In T5d, durante MAN e dopo il Reset, la temperatura del mosto è salita da 20,0 a 21,9 °C. In MAN la valvola del glicole resta al valore manuale (1,18 %) e il lievito scalda. È coerente con il modo manuale, non riguarda la prova sui sensori.
- Alla fine della prova la sequenza è in STANDBY con Mode 2 (MAN).
