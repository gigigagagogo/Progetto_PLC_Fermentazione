"""Prova T7 - client OPC UA (asyncua) verso la CPU in PLCSIM Advanced.

Endpoint senza sicurezza, utente anonimo: PLCSIM Advanced V3.0 offre solo
questo endpoint. Lo script non usa certificati, chiavi o password.

Uso:  python -I t7_client.py <cartella_risultati> [attesa_in_CARICO_s]
Scrive: T7_browse.txt, T7_letture.csv, T7_eventi.txt, T7_log.csv
"""
import asyncio
import csv
import sys
import time
from pathlib import Path

from asyncua import Client, ua

URL = "opc.tcp://192.168.0.1:4840"
NS_URI = "http://www.siemens.com/simatic-s7-opcua"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
ATTESA_CARICO = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0

GROUPS = {
    "Process": ["T_Fermenter", "P_Fermenter", "Level", "T_Glycol"],
    "Control": ["T_Setpoint", "P_Setpoint", "CoolingValveCmd", "VentValveCmd", "CoolingPumpCmd"],
    "Batch": ["BatchID", "RecipeID", "PhaseID", "PhaseElapsedTime", "BatchElapsedTime"],
    "Status": ["Mode", "AlarmCode", "AutoRunning", "ProcessReady", "AlarmActive"],
    "Alarms": ["TemperatureHigh", "PressureHigh", "PressureHighHigh", "CoolingFault", "SensorFault"],
    "Commands": ["Start", "Stop", "Ack", "Reset", "ReqAuto", "ReqMan", "RecipeID"],
}
TAGS = [f"{g}.{t}" for g, ts in GROUPS.items() for t in ts]
T0 = time.time()
eventi = []


def ev(msg):
    riga = f"{time.strftime('%H:%M:%S')}  t={time.time() - T0:6.1f} s  {msg}"
    print(riga)
    eventi.append(riga)


def nodo(c, ns, tag):
    g, t = tag.split(".")
    return c.get_node(ua.NodeId(f'"DB_OPCUA"."{g}"."{t}"', ns))


async def browse(c):
    righe = []
    plc = None
    for n in await c.nodes.objects.get_children():
        nome = (await n.read_browse_name()).Name
        righe.append(f"Objects/{nome}")
        if nome not in ("Server", "DeviceSet"):
            plc = n
    if plc is None:
        return righe
    for cartella in await plc.get_children():
        nome_c = (await cartella.read_browse_name()).Name
        figli = []
        try:
            figli = [(await f.read_browse_name()).Name for f in await cartella.get_children()]
        except ua.UaError:
            pass
        righe.append(f"  {nome_c}: {', '.join(figli) if figli else '(vuota)'}")
    return righe


async def logger(c, ns, stop):
    nodi = [nodo(c, ns, t) for t in TAGS]
    with open(OUT / "T7_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "ora"] + TAGS)
        while not stop.is_set():
            valori = await c.read_values(nodi)
            w.writerow([f"{time.time() - T0:.1f}", time.strftime("%H:%M:%S")]
                       + [float(v) if isinstance(v, (int, float)) else v for v in valori])
            f.flush()
            await asyncio.sleep(1.0)


async def scrivi(c, ns, tag, valore, tipo):
    await nodo(c, ns, tag).write_value(ua.DataValue(ua.Variant(valore, tipo)))


async def impulso(c, ns, tag):
    await scrivi(c, ns, tag, True, ua.VariantType.Boolean)
    await asyncio.sleep(0.5)
    await scrivi(c, ns, tag, False, ua.VariantType.Boolean)
    ev(f"impulso {tag} (TRUE 0,5 s, poi FALSE)")


async def leggi(c, ns, tag):
    return await nodo(c, ns, tag).read_value()


async def attendi(c, ns, tag, valore, timeout):
    t_fine = time.time() + timeout
    while time.time() < t_fine:
        if await leggi(c, ns, tag) == valore:
            return True
        await asyncio.sleep(0.2)
    return False


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    async with Client(URL, timeout=10) as c:
        ep = c.security_policy.URI.split("#")[-1]
        ev(f"connesso a {URL}, policy {ep}, utente anonimo")
        ns = await c.get_namespace_index(NS_URI)

        # 1. browse: solo DB_OPCUA deve essere visibile
        righe = await browse(c)
        (OUT / "T7_browse.txt").write_text("\n".join(righe) + "\n", encoding="utf-8")
        for r in righe:
            ev("browse " + r)

        # 2. lettura di una variabile interna: deve fallire
        interno = ua.NodeId('"DB_Process"."DI"."Consenso_Serbatoio"', ns)
        try:
            v = await c.get_node(interno).read_value()
            ev(f'lettura "DB_Process"."DI"."Consenso_Serbatoio" = {v}  (NON atteso)')
        except ua.UaStatusCodeError as e:
            ev(f'lettura "DB_Process"."DI"."Consenso_Serbatoio" rifiutata: {type(e).__name__}')

        # 3. 31 tag con UserAccessLevel
        ro = rw = 0
        with open(OUT / "T7_letture.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["tag", "valore", "UserAccessLevel", "scrivibile"])
            for tag in TAGS:
                n = nodo(c, ns, tag)
                val = await n.read_value()
                ual = (await n.read_attribute(ua.AttributeIds.UserAccessLevel)).Value.Value
                scr = bool(ual & ua.AccessLevel.CurrentWrite.mask)
                rw += scr
                ro += not scr
                w.writerow([tag, val, ual, "si" if scr else "no"])
        ev(f"letti {len(TAGS)} tag: {ro} sola lettura, {rw} scrivibili")

        # 4. scrittura su un tag di sola lettura: deve essere rifiutata
        try:
            await scrivi(c, ns, "Process.T_Fermenter", 99.0, ua.VariantType.Float)
            ev("scrittura 99.0 su Process.T_Fermenter ACCETTATA (NON atteso)")
        except ua.UaStatusCodeError as e:
            ev(f"scrittura 99.0 su Process.T_Fermenter rifiutata: {type(e).__name__}")

        # 5. comandi con log ogni 1 s
        stop = asyncio.Event()
        task = asyncio.create_task(logger(c, ns, stop))
        await asyncio.sleep(3)
        await scrivi(c, ns, "Commands.RecipeID", 0, ua.VariantType.Int16)
        ev("Commands.RecipeID = 0 in STANDBY")
        await asyncio.sleep(2)
        await impulso(c, ns, "Commands.ReqAuto")
        ok = await attendi(c, ns, "Status.Mode", 1, 5)
        ev(f"Status.Mode = {await leggi(c, ns, 'Status.Mode')} (atteso 1) {'ok' if ok else 'NO'}")
        await asyncio.sleep(2)
        await impulso(c, ns, "Commands.Start")
        ok = await attendi(c, ns, "Batch.PhaseID", 1, 10)
        ev(f"Batch.PhaseID = {await leggi(c, ns, 'Batch.PhaseID')} (atteso 1 CARICO) {'ok' if ok else 'NO'}")
        await asyncio.sleep(2)
        await scrivi(c, ns, "Commands.RecipeID", 1, ua.VariantType.Int16)
        ev("Commands.RecipeID = 1 durante CARICO (deve essere ignorato)")
        await asyncio.sleep(ATTESA_CARICO)
        ev(f"Batch.RecipeID = {await leggi(c, ns, 'Batch.RecipeID')} (atteso 0)")
        await impulso(c, ns, "Commands.Stop")
        ok = await attendi(c, ns, "Status.Mode", 3, 5)
        ev(f"Status.Mode = {await leggi(c, ns, 'Status.Mode')}, Batch.PhaseID = "
           f"{await leggi(c, ns, 'Batch.PhaseID')} (atteso 3 e 5) {'ok' if ok else 'NO'}")
        await asyncio.sleep(4)
        await impulso(c, ns, "Commands.Reset")
        ok = await attendi(c, ns, "Batch.PhaseID", 0, 5)
        ev(f"Batch.PhaseID = {await leggi(c, ns, 'Batch.PhaseID')} (atteso 0 STANDBY) {'ok' if ok else 'NO'}")
        await scrivi(c, ns, "Commands.RecipeID", 0, ua.VariantType.Int16)
        ev("Commands.RecipeID riportato a 0")
        await asyncio.sleep(5)
        stop.set()
        await task
    (OUT / "T7_eventi.txt").write_text("\n".join(eventi) + "\n", encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
