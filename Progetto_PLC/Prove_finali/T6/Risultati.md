# T6 – Manuale e STOP: risultati

**Data:** 14/12/2026.

**Ambiente:**
- S7-PLCSIM Advanced V3.0, istanza „Fermentatore" (192.168.0.1), CPU 1512C-1 PN;
- programma finale, nessuna modifica al codice;
- ricetta 0 (ALE), `DB_Comandi.ScalaTempo` = 100 (1 ciclo OB30 di 0,1 s reali = 10 s di processo).

**Comandi:**
- comandi di modalità e di lotto (ReqAuto, ReqMan, Start, Stop, Reset) da `DB_OPCUA.Commands`, scritti a impulso dalla tabella di controllo `Watch table_1`;
- comandi manuali da `DB_Process.Man`;
- consensi da `DB_Process.DI` (`Consenso_Serbatoio`, `Consenso_Carico`, `Consenso_Trasferimento`).

**Preimpostazioni prima della prova:**
- `Man.CoolingPump` = TRUE e `Man.VentValve` = TRUE: in MAN la pompa e lo sfiato seguono l'operatore;
- `Man.CoolingValve_pct` = 0: FB_TemperaturePID applica il valore manuale solo quando cambia, quindi la scrittura di 40 % durante la prova è un cambio reale.

**Registrazione:**
- Trace „Trace_1" nell'OB30 a ogni ciclo, 16 segnali:
  - sequenza: `Seq.Mode`, `Seq.PhaseID`, `Seq.PhaseElapsedTime`, `Seq.ErrorCode`;
  - misure: `AI.Level`, `AI.T_Fermenter`, `AI.P_Fermenter`;
  - comandi: `DO.InletValveCmd`, `DO.OutletValveCmd`, `DO.VentValveCmd`, `AO.Valve_CoolingCmd`, `DO.CoolingPumpCmd`;
  - operatore e consensi: `Man.InletValve`, `Man.OutletValve`, `DI.Consenso_Trasferimento`, `DI.Consenso_Carico`.
- La misura è salvata nel progetto come Traces › Measurements › **T6_finale** ed esportata in `T6_trace.csv`: 3000 campioni, 300 s reali.
- L'inizio della registrazione è alle 18:15:56,6. Nella tabella „t" indica i secondi reali da quell'istante.
- I primi 55 s circa sono la preparazione: chiusura dei manuali, Stop e Reset di un lotto precedente, ResetImpianto, ReqAuto.

**Esito: superata.** Tutti i risultati attesi sono stati osservati.

Il passo critico (c) è verificato ciclo per ciclo nel CSV, da 119,5 s a 130,2 s:
- `DO.InletValveCmd` e `DO.OutletValveCmd` restano a 0 in tutti i campioni, cioè non diventano TRUE neanche per un ciclo;
- `AI.Level` resta 80,0 %.

## Passi

| Tempo reale | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 18:16:11–18:16:29 (t = 15–32 s) | Preparazione: Man.Inlet/Outlet FALSE, Consenso_Trasferimento FALSE, Stop, Reset, ResetImpianto, ReqAuto | Impianto in AUTO, STANDBY | Mode 2 → 3 a 19,0 s, PhaseID 5 → 0 a 21,4 s, Mode 3 → 1 a 32,4 s | OK |
| 18:16:56 (t = 59,7 s) | Impulso Start, poi inoculo a tino pieno | CARICO, poi FERM a 80 % | PhaseID 0 → 1 a 59,7 s, 1 → 2 a 79,6 s; livello 80 %, ErrorCode 0 | OK |
| 18:17:31 (t = 94,9 s) | Impulso ReqMan | Mode = 2; sequenza congelata; valvola del glicole senza salto | Mode 1 → 2. PhaseID resta 2. PhaseElapsedTime fermo a 1530 s per tutto il MAN. Valvola glicole ferma a 5,404 % fino alla scrittura dell'operatore. Lo sfiato segue Man.VentValve (TRUE per tutto il MAN) | OK |
| (a) 18:17:40 (t = 104,0 s) | Man.InletValve = TRUE a livello 80 % | Carico chiuso: tino pieno | DO.InletValveCmd = 0, livello 80 % | OK |
| (b) 18:17:50 (t = 114,2 s) | Man.OutletValve = TRUE, Consenso_Trasferimento FALSE | Scarico chiuso: manca il consenso | DO.OutletValveCmd = 0 | OK |
| (c) 18:17:56 (t = 119,5 s) | Consenso_Trasferimento = TRUE con Man.Inlet e Man.Outlet entrambi TRUE | Carico e scarico richiesti insieme: entrambi chiusi, MAI TRUE neanche per un ciclo; livello 80 % | Da 119,5 s a 130,2 s (107 cicli): DO.InletValveCmd e DO.OutletValveCmd sempre 0; livello sempre 80,0 % | OK |
| (d) 18:18:06 (t = 130,2 s) | Man.InletValve = FALSE | Rimane solo lo scarico con consenso: si apre | DO.OutletValveCmd 0 → 1 a 130,2 s; il livello scende | OK |
| (e) 18:18:09 (t = 132,4 s) | Man.OutletValve = FALSE | Scarico chiuso | DO.OutletValveCmd 1 → 0 a 132,4 s; livello 69 % | OK |
| (f) 18:18:16–18:18:20 (t = 140,1–143,8 s) | Consenso_Trasferimento FALSE, Consenso_Carico FALSE, poi Man.InletValve = TRUE | Carico chiuso: manca il consenso | DO.InletValveCmd = 0, livello 69 % | OK |
| (g) 18:18:26 (t = 150,2 s) | Consenso_Carico = TRUE | Carico aperto, si chiude da solo a livello pieno | DO.InletValveCmd 0 → 1 a 150,2 s; 1 → 0 a 152,4 s con livello 80 %, mentre Man.InletValve è ancora TRUE. Man.InletValve FALSE a 160,8 s | OK |
| 18:18:40 (t = 164,3 s) | Man.CoolingValve_pct = 40 | In MAN la valvola del glicole segue l'operatore | AO.Valve_CoolingCmd 5,40 → 40,0 % nello stesso ciclo; T scende da 19,5 °C a 6,6 °C in 11 s reali (1100 s di processo) | OK |
| 18:18:52 (t = 175,5 s) | Impulso ReqAuto | Mode = 1; la sequenza riparte dal tempo lasciato; PID senza salto | Mode 2 → 1. PhaseElapsedTime riparte da 1530 (1530 → 1540 → 1550). La valvola parte da 40 % e scende in 10 cicli (34,95 → 30,26 → … → 0,51 %), senza gradino | OK |
| 18:19:30 (t = 213,6 s) | Stop = TRUE in FERM | STOP con priorità: Mode = 3, ERRORE 99, carico e scarico chiusi, glicole e sfiato attivi | Mode 1 → 3, PhaseID 2 → 5, ErrorCode 99. Inlet e Outlet = 0. Pompa glicole TRUE, valvola del PID 4,2–4,4 %, T 19,95–20,00 °C. Sfiato automatico: 12 commutazioni, P tra 0,186 e 0,302 bar. CodiceAllarme 0 | OK |
| tra 18:19:30 e 18:20:03 | Impulso Start in STOP, poi Stop = FALSE | Start ignorato; STOP resta memorizzato | Mode resta 3, PhaseID resta 5, ErrorCode 99 (visto in tabella; i comandi non sono nel Trace) | OK |
| 18:20:03 (t = 246,8 s) | Un solo Reset | ERRORE → STANDBY; Mode resta 3; nessuna ripartenza | PhaseID 5 → 0; Mode 3; NotReadyCode 1 (in tabella); pompa glicole FALSE e valvola 0 % dal ciclo dopo | OK |
| 18:20:12 (t = 255,7 s) | Impulso ReqAuto | Mode = 1; la sequenza resta in STANDBY senza nuovo Start | Mode 3 → 1. PhaseID resta 0 fino a fine registrazione (44 s reali). Carico e scarico chiusi | OK |

**Note sull'esecuzione:**
- Durante lo STOP il comando Start è rimasto TRUE per circa 10 s, perché il tasto di rilascio (Ctrl+F3) non è stato preso al primo colpo. È stato riportato a FALSE prima del Reset.
- Un primo tentativo della prova non è stato registrato: il Trace non era stato attivato. La prova è stata ripetuta da capo. I risultati in tabella sono della ripetizione registrata.

## Osservazioni

- Dopo il ritorno in AUTO, con la valvola vicina allo 0 %, l'uscita del PID ha oscillato tra 0 e 4 % per circa 12 s reali (176,5–188,7 s), poi si è stabilizzata.
  - Non ha effetti sul processo: la temperatura risale verso il setpoint come previsto.
  - È la stessa oscillazione già vista nella prova del 13/12. Non è una richiesta della T6, quindi è solo segnalata.
- In tabella ErrorCode = 99 resta come ultimo errore fino al prossimo Start, come in T3 per il codice 20.

## File

- `T6_trace.csv`: misura T6_finale esportata da TIA.

## Screenshot

| File | Didascalia |
|---|---|
| `T6_passo_c_TIA.png` | Trace di TIA, zoom 100–142 s. Sono visibili livello, DO.InletValveCmd, DO.OutletValveCmd, Man.InletValve, Man.OutletValve e Consenso_Trasferimento. Nel passo (c), da 119,5 s a 130,2 s, i due comandi reali restano a 0 e il livello resta a 80 %. Lo scarico si apre solo quando Man.InletValve torna FALSE (d). |
| `T6_trace_TIA.png` | Trace di TIA, misura completa (asse in minuti reali). |
| `T6_tabella_MAN.png` | Tabella di controllo in MAN durante il passo (a). Mode = 2, PhaseID = 2, PhaseElapsedTime fermo a 1530. Man.InletValve = TRUE ma DO.InletValveCmd = FALSE a livello 80 %. La valvola del glicole resta 5,40 %. |
| `T6_tabella_STOP.png` | Tabella di controllo in STOP. Mode = 3, PhaseID = 5, ErrorCode = 99. Carico e scarico chiusi, pompa del glicole attiva, valvola del PID 4,40 %, CodiceAllarme 0. |
| `T6_tabella_fine.png` | Tabella di controllo a fine prova. Mode = 1 (AUTO), PhaseID = 0 (STANDBY), nessun allarme, carico e scarico chiusi. ErrorCode 99 resta come ultimo errore. |
