"""Paso 1.1.4 · Indicadores de calidad GPS (NIC, NACp, SIL) por zonas.

Recorre las trazas de un día, se queda con los objetos 'detalles' que traen
calidad GPS y compara zonas (España y Báltico). Solo publica estadísticas
agregadas: nunca icao, matrícula ni indicativo.

Uso (desde la raíz del repo):
    python src/calidad_gps.py --dia 2026-12-08 -n 3000          # prueba rápida (~1 min)
    python src/calidad_gps.py --dia 2026-12-08 --md docs/calidad_gps_2026-12-08.md
    python src/calidad_gps.py --dia 2026-12-08 --procesos 1     # si va justo de RAM

Qué cuenta (solo filas que cumplen TODO):
  - la fila trae 'detalles' con nic o nac_p (la calidad no se arrastra a otras filas)
  - fuente 'adsb_icao' (posición enviada por el propio avión, no mlat ni TIS-B)
  - en vuelo (alt_baro distinta de 'ground')
  - dentro de una de las ZONAS
El indicador "degradado" solo se calcula con ADS-B versión 2 (ver docs/calidad_gps.md).
"""
from __future__ import annotations

import argparse
import datetime as dt
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.config import DATA_DIR  # noqa: E402
from src.inspeccionar_trazas import orden, pct  # noqa: E402
from src.trazas import leer_traza, listar_trazas  # noqa: E402

# Rectángulos aproximados (lat_min, lat_max, lon_min, lon_max)
ZONAS = {
    "espana": ("España peninsular y Baleares", 36.0, 43.8, -9.5, 3.4),
    "baltico": ("Mar Báltico y países ribereños del sur y este", 53.5, 60.5, 13.0, 30.0),
}

# Umbrales: por debajo de esto el GPS está degradado (ver docs/calidad_gps.md)
NIC_MIN = 7     # NIC 7 = radio de contención < 0,2 NM (370 m)
NACP_MIN = 8    # NACp 8 = error estimado (EPU) < 0,05 NM (93 m)
CAMPOS = ["version", "nic", "nac_p", "sil", "sil_type", "rc"]


def zona_de(lat: float, lon: float) -> str | None:
    for clave, (_, la0, la1, lo0, lo1) in ZONAS.items():
        if la0 <= lat <= la1 and lo0 <= lon <= lo1:
            return clave
    return None


def es_degradado(det: dict) -> bool | None:
    """True/False solo para ADS-B v2 con nic y nac_p; None si no se puede juzgar."""
    if det.get("version") != 2 or "nic" not in det or "nac_p" not in det:
        return None
    return det["nic"] < NIC_MIN or det["nac_p"] < NACP_MIN


def zona_vacia() -> dict:
    return {"objetos": 0, "v2": 0, "degradados": 0, "perdidos": 0,
            "valores": {c: Counter() for c in CAMPOS},
            "horas_v2": Counter(), "horas_deg": Counter(),
            "aviones": 0, "aviones_deg": 0}


def analizar_traza(d: dict) -> dict:
    """Resultado de UNA aeronave, por zona. No guarda ningún identificador."""
    res: dict[str, dict] = {}
    base = d.get("timestamp", 0)
    for fila in d.get("trace", []):
        det = fila[8] if len(fila) > 8 else None
        if not isinstance(det, dict) or ("nic" not in det and "nac_p" not in det):
            continue
        if (fila[9] if len(fila) > 9 else None) != "adsb_icao" or fila[3] == "ground":
            continue
        z = zona_de(fila[1], fila[2])
        if z is None:
            continue
        r = res.setdefault(z, zona_vacia())
        r["objetos"] += 1
        r["aviones"] = 1
        for c in CAMPOS:
            if c in det:
                r["valores"][c][det[c]] += 1
        deg = es_degradado(det)
        if deg is None:
            continue
        hora = dt.datetime.fromtimestamp(base + fila[0], dt.timezone.utc).hour
        r["v2"] += 1
        r["horas_v2"][hora] += 1
        if deg:
            r["degradados"] += 1
            r["horas_deg"][hora] += 1
            r["aviones_deg"] = 1
            if det["nic"] == 0 and det["nac_p"] == 0:
                r["perdidos"] += 1
    return res


def _trabajo(ruta: str) -> dict:
    try:
        return analizar_traza(leer_traza(ruta))
    except Exception:  # fichero corrupto: se cuenta aparte
        return {"_error": True}


def sumar(total: dict, parcial: dict) -> None:
    for z, r in parcial.items():
        t = total.setdefault(z, zona_vacia())
        for k in ("objetos", "v2", "degradados", "perdidos", "aviones", "aviones_deg"):
            t[k] += r[k]
        for c in CAMPOS:
            t["valores"][c].update(r["valores"][c])
        t["horas_v2"].update(r["horas_v2"])
        t["horas_deg"].update(r["horas_deg"])


def procesar(rutas: list[Path], procesos: int) -> tuple[dict, int]:
    total: dict = {}
    errores = 0
    t0 = time.time()
    if procesos > 1:
        ex = ProcessPoolExecutor(max_workers=procesos)
        it = ex.map(_trabajo, map(str, rutas), chunksize=200)
    else:
        ex, it = None, map(_trabajo, map(str, rutas))
    for i, parcial in enumerate(it, 1):
        if parcial.get("_error"):
            errores += 1
        else:
            sumar(total, parcial)
        if i % 5000 == 0 or i == len(rutas):
            print(f"  {i}/{len(rutas)} trazas · {time.time() - t0:.0f} s", flush=True)
    if ex:
        ex.shutdown()
    return total, errores


def tabla_valores(total: dict, campo: str) -> list[str]:
    """Distribución de un campo en cada zona, en % de los objetos de esa zona."""
    valores = sorted({v for r in total.values() for v in r["valores"][campo]}, key=orden)
    zs = [z for z in ZONAS if z in total]
    L = [f"| {campo} | " + " | ".join(zs) + " |", "|---|" + "---|" * len(zs)]
    for v in valores:
        celdas = []
        for z in zs:
            n = total[z]["valores"][campo][v]
            celdas.append(pct(n, sum(total[z]["valores"][campo].values())) if n else "")
        L.append(f"| {v} | " + " | ".join(celdas) + " |")
    return L


def a_markdown(total: dict, dia: str, n_trazas: int, n_dia: int, errores: int) -> str:
    zs = [z for z in ZONAS if z in total]
    L = [f"# Calidad GPS por zonas · día {dia}", "",
         f"Generado con `python src/calidad_gps.py --dia {dia} --md ...` sobre "
         f"{n_trazas} de {n_dia} trazas ({errores} ficheros ilegibles). "
         "Explicación de los campos y del criterio en [calidad_gps.md](calidad_gps.md).", "",
         "Filtro: filas con objeto `detalles`, fuente `adsb_icao`, en vuelo y dentro de la zona. "
         f"**Degradado** = ADS-B v2 con NIC < {NIC_MIN} o NACp < {NACP_MIN}. "
         "**Perdido** = NIC 0 y NACp 0 a la vez.", "",
         "## Zonas", "", "| zona | descripción | lat | lon |", "|---|---|---|---|"]
    for z in zs:
        nombre, la0, la1, lo0, lo1 = ZONAS[z]
        L.append(f"| {z} | {nombre} | {la0} a {la1} | {lo0} a {lo1} |")
    L += ["", "## Resumen", "",
          "| indicador | " + " | ".join(zs) + " |", "|---|" + "---|" * len(zs)]
    filas = [
        ("aeronaves con calidad GPS", lambda r: str(r["aviones"])),
        ("objetos con calidad GPS", lambda r: str(r["objetos"])),
        ("de ellos ADS-B v2", lambda r: f"{r['v2']} ({pct(r['v2'], r['objetos'])})"),
        ("objetos v2 degradados", lambda r: f"{r['degradados']} ({pct(r['degradados'], r['v2'])})"),
        ("objetos v2 perdidos (NIC 0 y NACp 0)", lambda r: f"{r['perdidos']} ({pct(r['perdidos'], r['v2'])})"),
        ("aeronaves con algún objeto degradado",
         lambda r: f"{r['aviones_deg']} ({pct(r['aviones_deg'], r['aviones'])})"),
    ]
    for nombre, f in filas:
        L.append(f"| {nombre} | " + " | ".join(f(total[z]) for z in zs) + " |")
    for campo in CAMPOS:
        L += ["", f"## Distribución de `{campo}` (% de los objetos de cada zona)", ""]
        L += tabla_valores(total, campo)
    L += ["", "## Objetos v2 degradados por hora UTC (% de los objetos v2 de esa hora)", "",
          "| hora | " + " | ".join(zs) + " |", "|---|" + "---|" * len(zs)]
    for h in range(24):
        celdas = [pct(total[z]["horas_deg"][h], total[z]["horas_v2"][h]) for z in zs]
        L.append(f"| {h:02d} | " + " | ".join(celdas) + " |")
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Compara la calidad GPS (NIC, NACp, SIL) por zonas")
    ap.add_argument("--dia", required=True, help="AAAA-MM-DD ya descargado")
    ap.add_argument("-n", type=int, help="solo n trazas al azar (prueba rápida)")
    ap.add_argument("--semilla", type=int, default=1)
    ap.add_argument("--procesos", type=int, default=2, help="procesos en paralelo (2 en un i3)")
    ap.add_argument("--md", type=Path, help="escribe el informe en este .md")
    args = ap.parse_args()

    carpeta = DATA_DIR / "raw" / args.dia / "traces"
    rutas = listar_trazas(carpeta)
    if not rutas:
        sys.exit(f"ERROR: no hay trace_full_*.json en {carpeta}")
    n_dia = len(rutas)
    if args.n and args.n < n_dia:
        rutas = sorted(random.Random(args.semilla).sample(rutas, args.n))
    print(f"Día {args.dia}: analizo {len(rutas)} de {n_dia} trazas con {args.procesos} procesos")

    total, errores = procesar(rutas, args.procesos)
    if not total:
        sys.exit("No hay datos de calidad GPS en las zonas definidas.")
    md = a_markdown(total, args.dia, len(rutas), n_dia, errores)
    print()
    print(md)
    if args.md:
        destino = args.md if args.md.is_absolute() else RAIZ / args.md
        destino.write_text(md, encoding="utf-8")
        print(f"Escrito {destino}")


if __name__ == "__main__":
    main()
