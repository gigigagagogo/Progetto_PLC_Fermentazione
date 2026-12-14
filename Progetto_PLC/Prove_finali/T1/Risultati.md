# T1 – Sequenza (progetto finale)

## Ambiente
- CPU: 1512C-1 PN (6ES7 512-1CK01-0AB0, FW V2.8), codice finale (commit cedc188)
- Simulatore: S7-PLCSIM Advanced V3.0, accesso online "PLCSIM" (Softbus), caricamento completo su istanza nuova
- Data: 14/12/2026, Trace avviato alle 18:09:29 (T1a) e 18:16:23 (T1b)
- ScalaTempo 100: 1 s reale = 100 s di processo. Trace nell'OB30 a ogni ciclo (0,1 s reali)
- Verifica del codice online prima della prova: `"Pressione".SfiatoForzato` presente, `DB_Recipe.Recipes[1].Timeout_Carico` = 43200,0
- Tabella: `Test_T1.xml` (quella di Test_Davide più 16 righe: Stop, Ack, RecipeID, SelectedID, Timeout_Carico, SfiatoForzato, BatchID, RecipeID, RecipeState, PhaseProgress, OutletValveCmd, DisponibileTrasferimento, ProcessoCompletato, Indice, UltimoLotto.RecipeID)

## T1a – ALE accorciata (Durata_Ferm 7200 s, Durata_Finale 3600 s)
Tempi reali dal Trace (`T1a_trace.csv`). Il tempo di processo è circa 100 volte quello reale.

| t reale | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 0,0 s | Recipes[0] 7200/3600 s, RecipeID 0, Consenso_Serbatoio TRUE | STANDBY, modo STOP | PhaseID 0, Mode 3 | OK |
| 17,1 s | impulso ReqAuto | AUTO, pronto | Mode 1, NotReadyCode 0 | OK |
| 32,4 s | impulso Start con Consenso_Carico FALSE | CARICO, valvola di carico chiusa, livello fermo | PhaseID 1, RecipeState 2, InletValveCmd FALSE per 20 s (200 campioni), livello 0,0 % | OK |
| 52,4 s | Consenso_Carico TRUE | valvola aperta, livello sale | InletValveCmd TRUE, livello 80 % a 68,4 s, poi valvola chiusa | OK |
| 78,5 s | impulso InoculoRichiesta (InoculoAbilitato TRUE, T 20,7 °C) | FERM | PhaseID 2 | OK |
| 78,5–150,5 s | – | PhaseProgress 0 → 100 in FERM | 0,0 → 99,9 % | OK |
| 150,5 s | fine FERM (7200 s di processo) | FINALE, PhaseProgress 0 finché il setpoint non arriva | PhaseID 3, PhaseProgress 0 durante la rampa 20 → 16 °C | OK |
| 276,9 s | setpoint raggiunto (SP 16,49 °C) | PhaseProgress da 0 a 100 | 0 → 99,7 % | OK |
| 312,8 s | fine FINALE | FINE, PhaseProgress 100, birra disponibile | PhaseID 4, PhaseProgress 100, DisponibileTrasferimento e ProcessoCompletato TRUE | OK |
| 335,7 s | Consenso_Trasferimento TRUE | scarico aperto | OutletValveCmd TRUE, livello 80 → 0 % | OK |
| 351,5 s | tino vuoto | STANDBY, RecipeState 3 | PhaseID 0, RecipeState 3, OutletValveCmd FALSE | OK |

Valori misurati a fine lotto (DB_Lotto.UltimoLotto e DB_Alarms):

| Grandezza | T1a | Esito |
|---|---|---|
| BatchID / RecipeID | 1 / 0 | OK |
| Durata_h | 8,86 h | OK |
| T_Min / T_Max / T_Media | 15,99 / 22,00 / 18,62 °C | OK |
| P_Max | 0,303 bar | OK |
| NumeroAllarmi | 0 | OK |
| NumeroCampioni | 9 | OK |
| NumeroEventi / Indice | 5 / 5 | OK: NumeroEventi uguale agli eventi scritti nel registro |
| ErrorCode | 0 in tutta la prova | OK |

## T1b – LAGER (RecipeID 1)
Tempi reali dal Trace (`T1b_trace.csv`).

| t reale | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| prima del Trace | Commands.RecipeID = 1 in STANDBY | ricetta 1 selezionata | DB_Recipe.SelectedID 1 | OK |
| 20,0 s | impulso Start | CARICO con Timeout_Carico 43200 s | PhaseID 1, Active.Timeout_Carico 43200,0, Seq.RecipeID 1, BatchID 2 | OK |
| 36,1 s | – | livello pieno, rampa di 1 °C/h verso 8–12 °C | livello 80 %, T da 21,9 °C in discesa | OK |
| ≈164 s | PhaseElapsedTime oltre 14400 s (vecchio timeout) | nessun ErrorCode 11 | schermata a 15630 s: PhaseID 1, ErrorCode 0 | OK |
| 387,8 s | InoculoAbilitato a 11,8 °C (PhaseElapsedTime ≈ 36440 s), impulso InoculoRichiesta | FERM senza errori | PhaseID 2, ErrorCode 0 | OK |
| 401,9 s | impulso Stop | uscita controllata | Mode 3, PhaseID 5, ErrorCode 99 (STOP dell'operatore) | OK |
| 418,7 s | impulso Reset | STANDBY | PhaseID 0 | OK |
| dopo il Trace | Commands.RecipeID = 0 | ricetta ALE di nuovo selezionata | SelectedID 0 | OK |

Il CARICO LAGER è durato circa 36 780 s di processo (367,8 s reali). Era sotto il nuovo timeout di 43 200 s, ma sopra quello vecchio di 14 400 s, che con il codice precedente avrebbe dato ErrorCode 11.

## Confronto con la T1 fatta prima (1516, lotto 1 con Consenso_Carico)
| Grandezza | Prima | Ora | Commento |
|---|---|---|---|
| T_Min / T_Max | 15,99 / 22,00 °C | 15,99 / 22,00 °C | uguali |
| P_Max | 0,303 bar | 0,303 bar | uguale |
| NumeroAllarmi | 0 | 0 | uguale |
| Eventi scritti | 5 | 5 (NumeroEventi = Indice = 5) | uguali |
| Durata_h | 10,71 h | 8,86 h | diversa: dipende da quanto si aspetta a mano in CARICO, all'inoculo e in FINE |
| NumeroCampioni | 11 | 9 | segue la durata del lotto |
| T_Media | 18,85 °C | 18,62 °C | segue la durata: meno tempo a 16 °C in FINE |

Le grandezze fisiche del processo (temperature limite e pressione massima) coincidono. Durata, numero di campioni e media dipendono solo dai tempi di attesa dell'operatore. Le novità del codice finale si comportano come atteso: PhaseProgress, NumeroEventi e il timeout LAGER.

## Screenshot
| File | Didascalia |
|---|---|
| T1a_01_standby_pronto.png | STANDBY in AUTO, NotReadyCode 0, ricetta ALE accorciata scritta |
| T1a_02_carico_senza_consenso.png | CARICO con Consenso_Carico FALSE: valvola di carico chiusa, livello 0 % |
| T1a_03a_fine_tabella.png | FINE: T 16,0 °C, livello 80 %, ErrorCode 0 |
| T1a_03b_fine_stato.png | FINE: PhaseProgress 100, DisponibileTrasferimento e ProcessoCompletato TRUE |
| T1a_04a_fine_lotto_DB_Lotto.png | Fine lotto: riepilogo in DB_Lotto (durata, T min/max/media, P max) |
| T1a_04b_fine_lotto_allarmi_ricetta.png | Fine lotto: RecipeState 3, NumeroEventi 5 = Indice 5, 0 allarmi, 9 campioni |
| T1a_05_trace.png | Trace T1a: lotto ALE completo, dal STANDBY allo scarico |
| T1b_01a_carico_oltre_14400.png | LAGER in CARICO a PhaseElapsedTime 15630 s, ErrorCode 0 |
| T1b_01b_timeout_43200.png | LAGER: Active.Timeout_Carico 43200, RecipeID 1, BatchID 2 |
| T1b_02_passaggio_FERM.png | LAGER: passaggio in FERM dopo l'inoculo a 11,8 °C |
| T1b_03_trace.png | Trace T1b: rampa di 1 °C/h in CARICO fino alla finestra 8–12 °C, FERM, Stop e Reset |

## File
- `T1a_trace.csv`, `T1a_trace.ttrecx`: misura della T1a (in TIA: Traces > Misure > Trace_T1)
- `T1b_trace.csv`, `T1b_trace.ttrecx`: misura della T1b (in TIA: Traces > Misure > Trace_T1_1)
- `Test_T1.xml`: tabella di controllo usata

## Anomalie e osservazioni
- Nessun risultato diverso dall'atteso.
- In FINALE PhaseProgress parte quando il setpoint arriva a 16,49 °C, cioè a 0,5 °C dal valore finale (16 °C). La "rampa finita" usa quindi una tolleranza di 0,5 °C.
- Dopo Stop e Reset la sequenza torna in STANDBY, ma ErrorCode resta 99 e Mode resta 3 (STOP) finché non arriva un nuovo ReqAuto. Questo è coerente con il comando di STOP (non è un errore), ma va tenuto presente leggendo la tabella.
- PhaseElapsedTime in STANDBY non si azzera dopo lo scarico: resta all'ultimo valore. Ininfluente sulla prova.
