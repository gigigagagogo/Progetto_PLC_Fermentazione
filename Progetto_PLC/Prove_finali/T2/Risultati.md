# T2 – Regolatore PID (progetto finale)

## Ambiente
- CPU: 1512C-1 PN (FW V2.8), codice finale (commit cedc188)
- Simulatore: S7-PLCSIM Advanced V3.0, accesso "PLCSIM" (Softbus)
- Data: 14/12/2026, prova eseguita tra le 20:46 e le 20:52 (ora del PC). Il Trace riporta 18:34:24, perché l'orologio della CPU simulata non è allineato a quello del PC
- ScalaTempo 100: un campione del Trace = 0,1 s reali = 10 s di processo, che è la risoluzione dei tempi
- Ricetta ALE con Recipes[0].Durata_Ferm = 86400 s. Lotto partito con il tino ancora pieno dalla T1b, quindi CARICO immediato. Inoculo a 21,7 °C, rampa in FERM fino a 20 °C, poi le prove a regime
- Kp 20 %/°C, Ti 600 s (valori del progetto)
- Tabella: `Test_T2.xml` (quella di Test_Davide più Seq.Mode, Commands.Stop, Commands.RecipeID)
- Trace: T_Fermenter, SetPointAttuale, UscitaValvola_pct, CaloreExtra, PhaseID, Errore PID

## Passi
| t reale (Trace) | Stimolo | Atteso | Osservato | Esito |
|---|---|---|---|---|
| 198,4 s | Active.RampaMax 0, Active.SP_Ferm 20 → 18 °C | gradino seguito senza oscillazioni | T a 18 °C, una sola sottoelongazione, nessuna oscillazione | OK |
| 231,2 s | SP_Ferm 18 → 20 °C | gradino seguito, anti-windup | valvola a 0 % (saturata) per 940 s di processo, nessuna sovraelongazione | OK |
| 271,8 s | CaloreExtra 0 → 0,002 °C/s | disturbo respinto, errore a regime nullo | picco +0,093 °C, ritorno a 20 °C, valvola da 2,0 a 4,0 % | OK |
| 301,8 s | CaloreExtra 0,002 → 0 °C/s | disturbo respinto | picco −0,094 °C, ritorno a 20 °C | OK |

## Indici misurati (secondi di processo, ±10 s)
| Prova | Tempo di risposta | Sovraelongazione / picco | Errore a regime | Valvola glicole |
|---|---|---|---|---|
| Gradino 20 → 18 °C | 140 s (fascia ±0,1 °C) | 0,083 °C (minimo 17,917 °C) | −0,001 °C | picco 42,4 % nello stesso ciclo, nessuna saturazione |
| Gradino 18 → 20 °C | 990 s (fascia ±0,1 °C) | nessuna (massimo 19,999 °C) | −0,001 °C | 0 % (saturata) per 940 s, poi risale all'1,6 % |
| Calore extra inserito | 1060 s (fascia ±0,02 °C) | +0,093 °C | +0,0003 °C | da 2,0 a 4,0 % |
| Calore extra tolto | 1070 s (fascia ±0,02 °C) | −0,094 °C | −0,0004 °C | da 3,5 a 1,5 % |

L'allarme 1 (scostamento) non è scattato, e non ci sono state oscillazioni dopo nessun gradino o disturbo.

## Confronto con la prova sulla 1516
| Prova | Indice | 1516 | 1512C (ora) |
|---|---|---|---|
| Gradino 20 → 18 | tempo di risposta | 142 s | 140 s |
| Gradino 20 → 18 | sottoelongazione | 0,076 °C (min 17,924) | 0,083 °C (min 17,917) |
| Gradino 20 → 18 | picco valvola | 44,8 % | 42,4 % |
| Gradino 18 → 20 | tempo di risposta | 536 s | 990 s |
| Gradino 18 → 20 | valvola saturata a 0 % | ≈450 s | 940 s |
| Calore extra inserito | picco / recupero | +0,092 °C / 1030 s | +0,093 °C / 1060 s |
| Calore extra tolto | picco / recupero | −0,095 °C / 1090 s | −0,094 °C / 1070 s |
| Valvola a regime | prima/dopo il disturbo | 3,3 → 5,6 % | 2,0 → 4,0 % |

I risultati NON sono identici, anche se il modello è a passo fisso. Gradino in discesa e disturbi tornano quasi uguali (differenze entro uno o due campioni del Trace). Il gradino in salita invece è molto più lento: 990 s contro 536 s.

Causa probabile, non verificata con una prova dedicata: in FB_PlantSimulation il calore del lievito è `K_CALORE_LIEVITO * AttivitaLievito`, e l'attività cala con la densità del mosto, che scende durante il lotto e si azzera solo a tino vuoto. In salita il PID non può riscaldare: la valvola resta chiusa e la temperatura sale solo con il calore del lievito. Con meno attività del lievito la salita è più lenta. Qui il lotto è partito con il tino ancora pieno dalla T1b (densità già scesa), e i gradini sono stati dati in un altro momento della FERM. Lo conferma anche la valvola a regime più bassa (2,0 % contro 3,3 %): serve meno freddo perché il lievito produce meno calore. Le differenze dipendono quindi dalle condizioni iniziali del lotto, non dal PID né dalla CPU.

## Screenshot
| File | Didascalia |
|---|---|
| T2_01_trace_completo.png | Trace T2 completo: CARICO, rampa in FERM a 20 °C, i due gradini e il disturbo |
| T2_02_trace_gradini.png | Trace: gradini di setpoint 20 → 18 → 20 °C con RampaMax 0 |
| T2_03_trace_disturbo.png | Trace: disturbo CaloreExtra 0,002 °C/s inserito e tolto |

## File
- `T2_trace.csv`, `T2_trace.ttrecx`: misura (in TIA: Traces > Misure > Trace_T2)
- `Test_T2.xml`: tabella di controllo

## Anomalie
- Tempo di risposta del gradino in salita diverso dalla prova sulla 1516 (990 s contro 536 s): spiegazione sopra, dipende dall'attività del lievito nel modello.
- Durante la prova, nel progetto TIA il commento della riga SP_Ferm della tabella Test_T2 è stato sovrascritto per errore con "18.0". Il file `Test_T2.xml` qui consegnato ha il commento corretto.
