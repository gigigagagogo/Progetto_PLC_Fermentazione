"""Grafici della relazione, generati dai CSV delle prove finali (Prove_finali/).

Uso (dalla cartella Relazione):  python -I strumenti/grafici.py
Scrive i PDF in figure/. Stesso stile per tutte le prove: asse in secondi reali
dall'inizio della registrazione, pannelli impilati con asse x comune.
"""
import csv
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

QUI = Path(__file__).resolve().parent.parent
PROVE = QUI.parent / "Prove_finali"
OUT = QUI / "figure"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "axes.grid": True,
    "grid.color": "#dddddd",
    "grid.linewidth": 0.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.fontsize": 7,
    "legend.frameon": False,
    "lines.linewidth": 1.0,
    "pdf.fonttype": 42,
})
BLU, ROSSO, VERDE, ARANCIO, GRIGIO, VIOLA = "#1f5fa8", "#c0392b", "#2e8b57", "#d4820f", "#7f7f7f", "#7d3c98"


def leggi(percorso):
    """Legge un CSV esportato da TIA (virgola o punto e virgola) e restituisce
    t (s reali dall'inizio) e un dizionario nome breve -> lista di valori."""
    testo = Path(percorso).read_text(encoding="utf-8-sig")
    sep = ";" if testo.splitlines()[0].count(";") > testo.splitlines()[0].count(",") else ","
    righe = list(csv.reader(testo.splitlines(), delimiter=sep))
    intest = [c.strip('"') for c in righe[0]]

    def num(x):
        x = x.strip()
        if x in ("True", "TRUE"):
            return 1.0
        if x in ("False", "FALSE"):
            return 0.0
        if sep == ";":
            x = x.replace(",", ".")
        try:
            return float(x)
        except ValueError:      # colonne di testo, per esempio l'ora
            return float("nan")

    dati = [[num(x) for x in r] for r in righe[1:] if r]
    col_t = 1 if intest[0] == "Sample" else 0
    t0 = dati[0][col_t]
    scala = 1000.0 if intest[0] == "Sample" else 1.0
    t = [(r[col_t] - t0) / scala for r in dati]
    serie = {}
    for i, nome in enumerate(intest):
        if i <= col_t:
            continue
        serie[nome] = [r[i] for r in dati]
        serie.setdefault(nome.split(".")[-1], serie[nome])
        if nome.startswith("DB_Process."):
            serie.setdefault(nome[len("DB_Process."):], serie[nome])
    return t, serie


def figura(n, altezze=None, larghezza=6.3, alto=None):
    alto = alto or 1.05 * n + 0.6
    fig, assi = plt.subplots(n, 1, sharex=True, figsize=(larghezza, alto),
                             gridspec_kw={"height_ratios": altezze or [1] * n})
    if n == 1:
        assi = [assi]
    return fig, assi


def salva(fig, assi, nome, xlabel="tempo reale [s]"):
    assi[-1].set_xlabel(xlabel)
    for a in assi:
        if not getattr(a, "senza_legenda", False):
            a.legend(loc="upper right", ncol=4)
    fig.align_ylabels(assi)
    fig.tight_layout(h_pad=0.4)
    fig.savefig(OUT / nome)
    if os.environ.get("ANTEPRIMA"):           # anteprima PNG per controllare i grafici
        fig.savefig(Path(os.environ["ANTEPRIMA"]) / nome.replace(".pdf", ".png"), dpi=110)
    plt.close(fig)
    print("scritto", nome)


def gradino(a, t, y, **kw):
    a.step(t, y, where="post", **kw)


def digitali(a, t, segnali):
    """Segnali Bool impilati: il nome sta sull'asse y, senza legenda."""
    n = len(segnali)
    for k, (nome, y, colore, *stile) in enumerate(segnali):
        off = (n - 1 - k) * 1.3
        a.step(t, [v + off for v in y], where="post", color=colore, ls=stile[0] if stile else "-")
    a.set_yticks([(n - 1 - k) * 1.3 + 0.5 for k in range(n)])
    a.set_yticklabels([x[0] for x in segnali], fontsize=6.5)
    a.tick_params(axis="y", length=0)
    a.set_ylim(-0.2, (n - 1) * 1.3 + 1.2)
    a.grid(False, axis="y")
    a.senza_legenda = True


# ---------------------------------------------------------------- T1
def t1():
    t, s = leggi(PROVE / "T1/T1a_trace.csv")
    fig, a = figura(5, [1, 1, 1.3, 1, 1])
    gradino(a[0], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    a[0].set_ylabel("fase")
    a[0].set_yticks(range(6))
    a[1].plot(t, s["Level"], color=BLU, label="livello [%]")
    a[1].set_ylabel("livello [%]")
    a[2].plot(t, s["T_Fermenter"], color=ROSSO, label="T mosto")
    a[2].plot(t, s["SetPointAttuale"], color=GRIGIO, ls="--", label="setpoint")
    a[2].set_ylabel("T [°C]")
    a[3].plot(t, s["PhaseProgress"], color=VERDE, label="PhaseProgress [%]")
    a[3].set_ylabel("avanz. [%]")
    digitali(a[4], t, [("Consenso_Carico", s["Consenso_Carico"], ARANCIO),
        ("InletValveCmd", s["InletValveCmd"], BLU),
        ("OutletValveCmd", s["OutletValveCmd"], VERDE)])
    a[4].set_ylabel("comandi")
    salva(fig, a, "T1a_grafico.pdf")

    t, s = leggi(PROVE / "T1/T1b_trace.csv")
    fig, a = figura(3, [1, 1.4, 1])
    gradino(a[0], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    gradino(a[0], t, s["Mode"], color=GRIGIO, label="Mode")
    a[0].set_ylabel("fase / modo")
    a[1].plot(t, s["T_Fermenter"], color=ROSSO, label="T mosto")
    a[1].plot(t, s["SetPointAttuale"], color=GRIGIO, ls="--", label="setpoint")
    a[1].axhspan(8, 12, color=VERDE, alpha=0.12, label="finestra di inoculo")
    a[1].set_ylabel("T [°C]")
    a[2].plot(t, s["Level"], color=BLU, label="livello [%]")
    a[2].plot(t, s["ErrorCode"], color=ROSSO, label="ErrorCode")
    a[2].set_ylabel("livello / codice")
    salva(fig, a, "T1b_grafico.pdf")


# ---------------------------------------------------------------- T2
def t2():
    t, s = leggi(PROVE / "T2/T2_trace.csv")
    fig, a = figura(3, [1.6, 1, 0.8])
    a[0].plot(t, s["T_Fermenter"], color=ROSSO, label="T mosto")
    a[0].plot(t, s["SetPointAttuale"], color=GRIGIO, ls="--", label="setpoint")
    a[0].set_ylabel("T [°C]")
    a[1].plot(t, s["UscitaValvola_pct"], color=BLU, label="valvola glicole [%]")
    a[1].set_ylabel("valvola [%]")
    a[2].plot(t, s["CaloreExtra"], color=ARANCIO, label="CaloreExtra [°C/s]")
    a[2].set_ylabel("disturbo")
    salva(fig, a, "T2_grafico.pdf")
    # dettaglio dei gradini e del disturbo
    fig, a = figura(2, [1.6, 1])
    i = [k for k, x in enumerate(t) if 190 <= x <= 340]
    a[0].plot([t[k] for k in i], [s["T_Fermenter"][k] for k in i], color=ROSSO, label="T mosto")
    a[0].plot([t[k] for k in i], [s["SetPointAttuale"][k] for k in i], color=GRIGIO, ls="--", label="setpoint")
    a[0].set_ylabel("T [°C]")
    a[1].plot([t[k] for k in i], [s["UscitaValvola_pct"][k] for k in i], color=BLU, label="valvola glicole [%]")
    a[1].set_ylabel("valvola [%]")
    salva(fig, a, "T2_dettaglio.pdf")


# ---------------------------------------------------------------- T3
def t3():
    t, s = leggi(PROVE / "T3/T3_trace.csv")
    fig, a = figura(5, [1.8, 0.8, 1, 1.2, 0.8])
    a[0].plot(t, s["P_Fermenter"], color=BLU, label="P")
    for v, c in ((0.30, VERDE), (0.20, VERDE), (0.45, ARANCIO), (0.60, ROSSO)):
        a[0].axhline(v, color=c, ls=":", lw=0.8)
    a[0].set_ylabel("P [bar]")
    gradino(a[1], t, s["MoltiplicatoreCO2"], color=ARANCIO, label="MoltiplicatoreCO2")
    a[1].set_ylabel("CO₂ ×")
    digitali(a[2], t, [("SfiatoForzato", s["SfiatoForzato"], ROSSO),
        ("VentValveCmd", s["VentValveCmd"], BLU)])
    a[2].set_ylabel("sfiato")
    digitali(a[3], t, [("High", s["PressioneHigh"], ARANCIO),
        ("AL_PressioneHigh", s["AL_PressioneHigh"], VIOLA),
        ("High-High", s["PressioneHighHigh"], ROSSO),
        ("AllarmeBloccante", s["AllarmeBloccante"], GRIGIO)])
    a[3].set_ylabel("soglie")
    gradino(a[4], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    a[4].set_ylabel("fase")
    salva(fig, a, "T3_grafico.pdf")
    # dettaglio isteresi
    fig, a = figura(2, [2, 0.7], alto=2.6)
    i = [k for k, x in enumerate(t) if 22 <= x <= 72]
    a[0].plot([t[k] for k in i], [s["P_Fermenter"][k] for k in i], color=BLU, marker=".", ms=2, label="P")
    a[0].axhline(0.30, color=VERDE, ls=":", lw=0.8)
    a[0].axhline(0.20, color=VERDE, ls=":", lw=0.8)
    a[0].set_ylabel("P [bar]")
    gradino(a[1], [t[k] for k in i], [s["VentValveCmd"][k] for k in i], color=BLU, label="VentValveCmd")
    a[1].set_yticks([0, 1])
    a[1].set_ylabel("sfiato")
    salva(fig, a, "T3_isteresi.pdf")


# ---------------------------------------------------------------- T4
def t4():
    t, s = leggi(PROVE / "T4/T4_trace.csv")
    fig, a = figura(5, [1, 1.3, 1, 1.2, 1])
    gradino(a[0], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    a[0].set_ylabel("fase")
    a[1].plot(t, s["T_Fermenter"], color=ROSSO, label="T mosto")
    a[1].plot(t, s["SetPointAttuale"], color=GRIGIO, ls="--", label="setpoint")
    a[1].set_ylabel("T [°C]")
    a[2].plot(t, s["Valve_CoolingCmd"], color=BLU, label="valvola glicole [%]")
    a[2].set_ylabel("valvola [%]")
    digitali(a[3], t, [("GuastoPompa", s["GuastoPompa"], ROSSO),
        ("CoolingPumpCmd", s["CoolingPumpCmd"], BLU),
        ("CoolingPump_Fbk", s["CoolingPump_Fbk"], VERDE)])
    a[3].set_ylabel("pompa")
    gradino(a[4], t, s["CodiceAllarme"], color=ARANCIO, label="CodiceAllarme")
    gradino(a[4], t, [v / 10 for v in s["ErrorCode"]], color=ROSSO, label="ErrorCode / 10")
    a[4].plot(t, [v / 10 for v in s["Level"]], color=BLU, label="livello / 10 [%]")
    a[4].set_ylabel("codici")
    salva(fig, a, "T4_grafico.pdf")


def t4_lampada():
    """Verifica della lampada dopo la correzione del lampeggio (19/12/2026)."""
    t, s = leggi(PROVE / "T4_lampada/T4_lampada.csv")
    fig, a = figura(4, [1, 1, 1, 1.4])
    gradino(a[0], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    a[0].set_ylabel("fase")
    gradino(a[1], t, s["CodiceAllarme"], color=ARANCIO, label="CodiceAllarme")
    gradino(a[1], t, [v / 10 for v in s["ErrorCode"]], color=ROSSO, label="ErrorCode / 10")
    a[1].set_ylabel("codici")
    digitali(a[2], t, [("GuastoPompa", s["GuastoPompa"], ROSSO),
        ("CoolingPump_Fbk", s["CoolingPump_Fbk"], VERDE),
        ("Ack", s["Ack"], BLU), ("Reset", s["Reset"], GRIGIO)])
    a[2].set_ylabel("stimoli")
    digitali(a[3], t, [("Sirena", s["Sirena"], ARANCIO),
        ("Lampada", s["Lampada"], VIOLA),
        ("DO.AlarmLamp", s["DO.AlarmLamp"], BLU, "--")])
    a[3].set_ylabel("segnalazioni")
    salva(fig, a, "T4_lampada.pdf")

    # dettaglio: lampeggio, poi ACK a 17,9 s e lampada fissa
    i = [k for k, x in enumerate(t) if 12.0 <= x <= 24.0]
    tt = [t[k] for k in i]
    fig, a = figura(1, alto=1.6)
    digitali(a[0], tt, [("Ack", [s["Ack"][k] for k in i], BLU),
        ("Sirena", [s["Sirena"][k] for k in i], ARANCIO),
        ("Lampada", [s["Lampada"][k] for k in i], VIOLA)])
    salva(fig, a, "T4_lampada_dettaglio.pdf")


# ---------------------------------------------------------------- T5
def t5():
    t, s = leggi(PROVE / "T5/T5_trace.csv")
    fig, a = figura(6, [1, 1.3, 1, 1.2, 1.2, 1])
    gradino(a[0], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    gradino(a[0], t, s["Seq.Mode"], color=GRIGIO, label="Mode")
    a[0].set_ylabel("fase / modo")
    a[1].plot(t, [min(v, 30) for v in s["T_Fermenter"]], color=ROSSO, label="T misurata (tagliata a 30)")
    a[1].plot(t, s["T_Mosto"], color=GRIGIO, ls="--", label="T vera del modello")
    a[1].set_ylabel("T [°C]")
    a[2].plot(t, s["UscitaValvola_pct"], color=BLU, label="valvola glicole [%]")
    gradino(a[2], t, s["ControlloSospeso"], color=ARANCIO, label="ControlloSospeso")
    a[2].set_ylabel("PID")
    a[3].plot(t, [max(min(v, 1.5), -1.2) for v in s["P_Fermenter"]], color=BLU, label="P misurata (tagliata)")
    a[3].set_ylabel("P [bar]")
    digitali(a[4], t, [("SfiatoForzato", s["SfiatoForzato"], ROSSO),
        ("VentValveCmd", s["VentValveCmd"], BLU)])
    a[4].set_ylabel("sfiato")
    gradino(a[5], t, s["CodiceAllarme"], color=ARANCIO, label="CodiceAllarme")
    gradino(a[5], t, [v / 10 for v in s["ErrorCode"]], color=ROSSO, label="ErrorCode / 10")
    a[5].set_ylabel("codici")
    salva(fig, a, "T5_grafico.pdf")


# ---------------------------------------------------------------- T6
def t6():
    t, s = leggi(PROVE / "T6/T6_trace.csv")
    fig, a = figura(5, [1, 1, 1.4, 1, 1.2])
    gradino(a[0], t, s["Seq.PhaseID"], color=BLU, label="PhaseID")
    gradino(a[0], t, s["Seq.Mode"], color=GRIGIO, label="Mode")
    a[0].set_ylabel("fase / modo")
    a[1].plot(t, s["Level"], color=BLU, label="livello [%]")
    a[1].set_ylabel("livello [%]")
    digitali(a[2], t, [("Man.InletValve", s["Man.InletValve"], GRIGIO),
        ("InletValveCmd", s["InletValveCmd"], BLU),
        ("Man.OutletValve", s["Man.OutletValve"], GRIGIO, "--"),
        ("OutletValveCmd", s["OutletValveCmd"], VERDE)])
    a[2].set_ylabel("carico / scarico")
    a[3].plot(t, s["Valve_CoolingCmd"], color=BLU, label="valvola glicole [%]")
    a[3].set_ylabel("valvola [%]")
    a[4].plot(t, s["T_Fermenter"], color=ROSSO, label="T mosto [°C]")
    a[4].plot(t, [v * 50 for v in s["P_Fermenter"]], color=ARANCIO, label="P × 50 [bar]")
    a[4].set_ylabel("T / P")
    salva(fig, a, "T6_grafico.pdf")
    # dettaglio passi a-g
    fig, a = figura(3, [1, 1.6, 0.8])
    i = [k for k, x in enumerate(t) if 98 <= x <= 165]
    tt = [t[k] for k in i]

    def g(n):
        return [s[n][k] for k in i]

    a[0].plot(tt, g("Level"), color=BLU, label="livello [%]")
    a[0].set_ylabel("livello [%]")
    digitali(a[1], tt, [("Man.InletValve", g("Man.InletValve"), GRIGIO),
        ("InletValveCmd", g("InletValveCmd"), BLU),
        ("Man.OutletValve", g("Man.OutletValve"), GRIGIO, "--"),
        ("OutletValveCmd", g("OutletValveCmd"), VERDE)])
    a[1].set_ylabel("valvole")
    digitali(a[2], tt, [("Consenso_Trasferimento", g("Consenso_Trasferimento"), ARANCIO),
        ("Consenso_Carico", g("Consenso_Carico"), VIOLA)])
    a[2].set_ylabel("consensi")
    for x, lettera in ((104.0, "a"), (114.2, "b"), (119.5, "c"), (130.2, "d"), (132.4, "e"),
                       (143.8, "f"), (150.2, "g")):
        for ax in a:
            ax.axvline(x, color="#bbbbbb", lw=0.6)
        a[0].text(x + 0.3, 81.5, lettera, fontsize=7)
    a[0].set_ylim(67, 83)
    salva(fig, a, "T6_passi.pdf")


# ---------------------------------------------------------------- T7
def t7():
    t, s = leggi(PROVE / "T7/T7_log.csv")
    fig, a = figura(3, [1, 1, 1], alto=3.0)
    gradino(a[0], t, s["Status.Mode"], color=GRIGIO, label="Status.Mode")
    gradino(a[0], t, s["Batch.PhaseID"], color=BLU, label="Batch.PhaseID")
    a[0].set_ylabel("modo / fase")
    gradino(a[1], t, s["Commands.RecipeID"], color=ARANCIO, label="Commands.RecipeID")
    gradino(a[1], t, [v + 0.03 for v in s["Batch.RecipeID"]], color=BLU, label="Batch.RecipeID")
    a[1].set_ylabel("ricetta")
    a[1].set_yticks([0, 1])
    a[2].plot(t, s["Process.Level"], color=BLU, label="Process.Level [%]")
    a[2].set_ylabel("livello [%]")
    salva(fig, a, "T7_comandi.pdf", xlabel="tempo dall'avvio del client [s]")

    # coerenza: misura precedente, fatta prima della chiusura dei DB interni
    t, s = leggi(QUI.parent / "Relazione_T7/T7_opcua_log.csv")
    coppie = (("Process.T_Fermenter", "T mosto [°C]"), ("Process.Level", "livello [%]"),
              ("Control.CoolingValveCmd", "valvola glicole [%]"), ("Batch.PhaseID", "fase"))
    fig, a = figura(4, alto=4.2)
    for ax, (n, et) in zip(a, coppie):
        ax.plot(t, s[n], color=BLU, lw=1.6, label="OPC UA")
        ax.plot(t, s["src." + n], color=ARANCIO, lw=0.8, ls="--", label="DB_Process")
        ax.set_ylabel(et)
    salva(fig, a, "T7_coerenza.pdf", xlabel="tempo dall'avvio del client [s]")


if __name__ == "__main__":
    import sys
    OUT.mkdir(exist_ok=True)
    tutte = (t1, t2, t3, t4, t4_lampada, t5, t6, t7)
    scelte = sys.argv[1:]          # per esempio: python -I strumenti/grafici.py t4_lampada
    for f in tutte:
        if not scelte or f.__name__ in scelte:
            f()
