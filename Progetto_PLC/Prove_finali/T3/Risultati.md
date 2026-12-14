# T3 – Pressione: risultati

**Data:** 14/12/2026.

**Ambiente:**
- S7-PLCSIM Advanced V3.0, istanza „Fermentatore" (192.168.0.1), CPU 1512C-1 PN;
- programma finale, nessuna modifica al codice;
- ricetta 0 (ALE), `DB_Comandi.ScalaTempo` = 100 (1 ciclo OB30 di 0,1 s reali = 10 s di processo).

**Comandi:**
- comandi di lotto (Start, Ack, Reset, ReqAuto) da `DB_OPCUA.Commands`, scritti a impulso dalla tabella di controllo `Watch table_1`;
- stimolo da `DB_Comandi.MoltiplicatoreCO2`;
- in tabella anche `DI.Consenso_Serbatoio`, `DI.Consenso_Carico` e `DI.Consenso_Trasferimento`.

**Registrazione:**
- Trace „Trace" nell'OB30 a ogni ciclo, 12 segnali:
  - `AI.P_Fermenter`, `DO.VentValveCmd`;
  - `Pressione.PressioneHigh`, `Pressione.PressioneHighHigh`, `Pressione.SfiatoForzato`;
  - `Allarmi.AllarmeBloccante`, `Allarmi.AL_PressioneHigh`, `Allarmi.CodiceAllarme`;
  - `DB_Comandi.MoltiplicatoreCO2`;
  - `Seq.PhaseID`, `Seq.ErrorCode`, `Seq.Mode`.
- La misura è salvata nel progetto come Traces › Measurements › **T3_finale** ed esportata in `T3_trace.csv`: 3950 campioni, 395 s reali.
- L'inizio della registrazione è alle 18:01:36,9. Nella tabella „t" indica i secondi reali da quell'istante.

**Esito: superata.** Tutti i risultati attesi sono stati osservati.

## Passi

| Tempo reale | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 18:01:40 (t = 3,3 s) | ResetImpianto, ReqAuto, impulso Start; inoculo a tino pieno | STANDBY → CARICO → FERM | PhaseID 0 → 1 a 3,3 s, 1 → 2 a 21,8 s; Mode = 1 per tutta la prova | OK |
| 18:01:58–18:02:48 (t = 21,8–71,2 s) | MoltiplicatoreCO2 = 1 | Lo sfiato si apre a 0,30 bar e si richiude a 0,20 bar (isteresi) | Dente di sega. Apertura al primo campione ≥ 0,30 bar (0,3000–0,3169; prima 0,290–0,2999). Ultimo campione aperto 0,2016–0,2187; chiusura al campione dopo, 0,1827–0,1985. 25 aperture in tutta la prova | OK |
| 18:02:48 (t = 71,2 s) | MoltiplicatoreCO2 = 10 | Sfiato aperto in modo continuo, nessun allarme | Sfiato sempre aperto, P sotto 0,45 bar, nessun allarme | OK |
| 18:03:39 (t = 122,1 s) | MoltiplicatoreCO2 = 20 | PressioneHigh a 0,45 bar; AL_PressioneHigh solo dopo 60 s | PressioneHigh TRUE da 124,2 s (0,451 bar) a 166,8 s (0,4299 bar): 42,6 s < 60 s, quindi AL_PressioneHigh non scatta. Sequenza in FERM | OK |
| 18:04:34 (t = 177,5 s) | MoltiplicatoreCO2 = 35 | High-High a 0,60 bar: SfiatoForzato e VentValveCmd TRUE, allarme bloccante, sequenza in ERRORE | PressioneHigh di nuovo TRUE a 177,5 s. A 178,25 s (P = 0,6108 bar) PressioneHighHigh, SfiatoForzato, VentValveCmd e AllarmeBloccante TRUE nello stesso ciclo. A 178,4 s PhaseID 2 → 5, ErrorCode = 20, CodiceAllarme = 5. P max 0,724 bar a 182,4 s | OK |
| 18:05:34 (t = 237,5 s) | (P sopra 0,45 bar) | AL_PressioneHigh dopo 60 s | AL_PressioneHigh TRUE a 237,5 s, cioè 60,0 s dopo la salita di PressioneHigh (177,5 s). CodiceAllarme resta 5 (più grave) | OK |
| 18:06:04 (t = 268,0 s) | MoltiplicatoreCO2 = 1 | HH rientra; l'allarme resta memorizzato | A 268,0 s PressioneHighHigh FALSE (0,5955 → 0,5376 bar), SfiatoForzato FALSE. AllarmeBloccante resta TRUE, PhaseID resta 5 | OK |
| ≈ 18:06:23 | Impulso Ack | Allarmi riconosciuti, nessun cambio di fase | Sequenza ancora in ERRORE (Ack non registrato nel Trace) | OK |
| 18:06:28 (t = 291,3 s) | Un solo Reset | Con un solo Reset: allarmi cancellati e ritorno in STANDBY | A 291,3 s AllarmeBloccante, CodiceAllarme e AL_PressioneHigh a 0. A 291,4 s (ciclo dopo) PhaseID 5 → 0. ErrorCode 20 resta come ultimo errore. Poi lo sfiato riprende il dente di sega | OK |

**Nota sull'esecuzione:** il comando Reset è rimasto TRUE per circa 5 s, perché il tasto di rilascio (Ctrl+F3) non è stato preso al primo colpo ed è stato ripetuto. È comunque un solo fronte di salita, quindi conta come un solo Reset.

## Soglie misurate

| Soglia | Valore di progetto | Misurato |
|---|---|---|
| Apertura sfiato | 0,30 bar | prima apertura al primo campione ≥ 0,30 (0,3000–0,3169 bar) |
| Chiusura sfiato | 0,20 bar | chiusura al primo campione < 0,20 (0,1827–0,1985 bar) |
| PressioneHigh | 0,45 / rientro 0,43 bar | 0,451 / 0,4299 bar |
| Ritardo AL_PressioneHigh | 60 s | 60,0 s |
| PressioneHighHigh | 0,60 / rientro 0,58 bar | 0,6108 / 0,5376 bar (passo di un ciclo) |

## File

- `T3_trace.csv`: misura T3_finale esportata da TIA.

## Screenshot

| File | Didascalia |
|---|---|
| `T3_isteresi_TIA.png` | Trace di TIA, zoom 22–75 s. Si vedono solo P_Fermenter e VentValveCmd. Lo sfiato si apre a 0,30 bar e si richiude a 0,20 bar. |
| `T3_trace_TIA.png` | Trace di TIA, misura completa con tutti i segnali (asse in minuti reali). |
| `T3_tabella_HighHigh.png` | Tabella di controllo dopo il superamento di 0,60 bar. PressioneHighHigh, AL_PressioneHighHigh, SfiatoForzato, VentValveCmd e AllarmeBloccante sono TRUE. PhaseID = 5 (ERRORE), ErrorCode = 20, CodiceAllarme = 5. |
| `T3_tabella_dopo_Reset.png` | Tabella di controllo dopo Ack e un solo Reset. PhaseID = 0 (STANDBY), nessun allarme attivo. |
