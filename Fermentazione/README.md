# Fermentazione – scheletro del progetto (TIA Portal V16)

Struttura di base suggerita dal professore, con i blocchi **vuoti** (nessuna variabile, nessun codice).
Compila con 0 errori e 0 avvisi.

CPU: 1516-3 PN/DP, 6ES7 516-3AN02-0AB0, FW V2.8.

| Blocco | Tipo | Ruolo |
|---|---|---|
| `Main` | OB1 | coordinamento generale |
| `OB_Cyclic100ms` | OB30 Cyclic interrupt, 100 ms | controllo a tempo di campionamento costante (PID) |
| `FB_FermentationSequence` | FB1 | macchina a stati delle fasi del batch |
| `FB_TemperaturePID` | FB2 | regolatore PID, modalità e limitazioni |
| `FB_PressureControl` | FB3 | soglie e logica della valvola CO₂ |
| `FB_Alarms` | FB4 | rilevazione, ACK, reset e codici allarme |
| `FB_PlantSimulation` | FB5 | dinamica semplificata T/P/livello |
| `DB_Recipe` | DB1 | parametri della ricetta |
| `DB_Process` | DB2 | stati e dati di processo |
| `DB_Alarms` | DB3 | allarmi |
| `DB_OPCUA` | DB4 | interfaccia di comunicazione OPC UA |

## Contenuto

- `Fermentazione.zap16`: archivio del progetto TIA. Aprirlo con *Progetto → Disarchivia*.
- `scl/`: gli stessi blocchi come sorgenti SCL (testo), utili per vedere le differenze in git.

## Lavorare in due in parallelo

Il progetto TIA è un file binario: git non può unire due versioni modificate in parallelo.
Per questo:

1. Dividetevi i **blocchi**: ognuno modifica solo i propri.
2. Quando un blocco è pronto, esportatelo in SCL: tasto destro sul blocco → *Genera sorgente dai blocchi* →
   salvare sopra il file corrispondente in `scl/`. Fate commit e push del solo file `.scl`.
3. L'altro fa pull e importa: *Sorgenti esterne → Aggiungi nuovo file esterno* → scegliere il `.scl` →
   tasto destro → *Genera blocchi dalla sorgente*.
4. Quando si chiude una tappa, uno solo aggiorna `Fermentazione.zap16` (*Progetto → Archivia*) e fa push.

I file `.scl` devono restare con fine riga Windows (CRLF), altrimenti TIA dà "Fine del file inaspettata":
lo garantisce `.gitattributes`.

Nota: un OB generato da sorgente nasce di tipo *Program cycle*. `OB_Cyclic100ms` non va reimportato da
sorgente: modificatelo direttamente in TIA.
