"""Paso 1.1.3 · Abre una muestra de trazas y resume qué hay en cada campo.

Uso (desde la raíz del repo):
    python src/inspeccionar_trazas.py                  # 8 trazas al azar del último día
    python src/inspeccionar_trazas.py -n 10 --semilla 3
    python src/inspeccionar_trazas.py --dia 2026-12-08 --md docs/ejemplos_trazas.md

Imprime, por cada traza: cabecera (icao, matrícula, tipo...), nº de puntos,
hora de inicio y las 3 primeras filas en crudo y decodificadas. Al final, un
resumen global por posición del array, flags, fuentes y campos de calidad GPS.
Con --md escribe ese resumen en Markdown (para docs/).
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.config import DATA_DIR  # noqa: E402
from src.trazas import (CAMPOS, FLAGS, NOMBRES, decodificar_punto,  # noqa: E402
                        leer_traza, listar_trazas)

CALIDAD = ["version", "nic", "rc", "nac_p", "nac_v", "sil", "sil_type", "gva", "sda",
           "nic_baro"]
PRIVADOS = {"flight", "squawk"}  # no se publican en docs/


def ultimo_dia(raw: Path) -> Path:
    dias = sorted(p for p in raw.glob("????-??-??") if (p / "traces").is_dir())
    if not dias:
        sys.exit(f"ERROR: no hay ningún día descargado en {raw}")
    return dias[-1]


def tipo(v) -> str:
    return "null" if v is None else type(v).__name__


class Resumen:
    """Acumula estadísticas de todas las filas vistas."""

    def __init__(self):
        self.filas = 0
        self.no_nulos = Counter()
        self.tipos = {n: Counter() for n in NOMBRES}
        self.minimo, self.maximo, self.ejemplo = {}, {}, {}
        self.flags = Counter()
        self.fuentes = Counter()
        self.con_detalles = 0
        self.claves_detalles = Counter()
        self.calidad = {c: Counter() for c in CALIDAD}
        self.longitudes = Counter()
        self.intervalos: list[float] = []
        self.ejemplo_detalles = None

    def anadir(self, traza: dict) -> None:
        filas = traza.get("trace", [])
        previo = None
        for fila in filas:
            self.filas += 1
            self.longitudes[len(fila)] += 1
            for i, nombre in enumerate(NOMBRES):
                v = fila[i] if i < len(fila) else None
                self.tipos[nombre][tipo(v)] += 1
                if v is None:
                    continue
                self.no_nulos[nombre] += 1
                self.ejemplo.setdefault(nombre, v)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    self.minimo[nombre] = min(self.minimo.get(nombre, v), v)
                    self.maximo[nombre] = max(self.maximo.get(nombre, v), v)
            flags = fila[6] if len(fila) > 6 else 0
            for bit, nombre in FLAGS.items():
                if flags and flags & bit:
                    self.flags[nombre] += 1
            self.fuentes[fila[9] if len(fila) > 9 else None] += 1
            det = fila[8] if len(fila) > 8 else None
            if isinstance(det, dict):
                self.con_detalles += 1
                self.claves_detalles.update(det.keys())
                for c in CALIDAD:
                    if c in det:
                        self.calidad[c][det[c]] += 1
                if self.ejemplo_detalles is None and "nac_p" in det:
                    self.ejemplo_detalles = fila
            if previo is not None:
                self.intervalos.append(fila[0] - previo)
            previo = fila[0]


def pct(a: int, b: int) -> str:
    """Porcentaje con 1 decimal; los valores pequeños no se redondean a 0 ni a 100."""
    if not b:
        return "-"
    v = 100 * a / b
    if 0 < v < 0.1:
        return "<0.1 %"
    if 99.9 < v < 100:
        return ">99.9 %"
    return f"{v:.1f} %"


def orden(v) -> tuple:
    """Ordena números como números (8 < 10) y deja los textos detrás."""
    return (0, v, "") if isinstance(v, (int, float)) else (1, 0, str(v))


def corto(v, n: int = 40) -> str:
    s = json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[: n - 1] + "…"


def imprimir_traza(ruta: Path, d: dict) -> None:
    filas = d.get("trace", [])
    print("=" * 78)
    print(f"{ruta.parent.name}/{ruta.name}")
    cab = {k: v for k, v in d.items() if k != "trace"}
    print(f"  cabecera: {json.dumps(cab, ensure_ascii=False)}")
    if not filas:
        print("  (sin puntos)")
        return
    ini = decodificar_punto(d["timestamp"], filas[0])
    fin = decodificar_punto(d["timestamp"], filas[-1])
    horas = (fin["t"] - ini["t"]) / 3600
    print(f"  puntos: {len(filas)} · de {ini['hora_utc']:%H:%M:%S} a "
          f"{fin['hora_utc']:%H:%M:%S} UTC ({horas:.1f} h)")
    for fila in filas[:3]:
        print(f"  crudo: {corto(fila, 150)}")
    p = {k: v for k, v in ini.items() if v is not None and k != "detalles"}
    p["hora_utc"] = f"{ini['hora_utc']:%Y-%m-%d %H:%M:%S}"
    print(f"  decodificado[0]: {p}")


def a_markdown(res: Resumen, muestra: list[tuple[Path, dict]], dia: Path,
               semilla: int, total: int) -> str:
    L = [f"# Ejemplos reales de trazas · día {dia.name}", "",
         f"Generado con `python src/inspeccionar_trazas.py --dia {dia.name} -n {len(muestra)} "
         f"--semilla {semilla} --md ...`. Muestra de {len(muestra)} trazas de {total} "
         f"({res.filas} filas). Formato de referencia: [formato_trazas.md](formato_trazas.md).",
         "", "## Trazas de la muestra", "",
         "Sin icao, matrícula ni indicativo: criterio del proyecto (no señalar aeronaves concretas).",
         "", "| tipo (t) | descripción | puntos | inicio UTC | horas | fuentes |",
         "|---|---|---|---|---|---|"]
    for _, d in muestra:
        filas = d.get("trace", [])
        if filas:
            ini = decodificar_punto(d["timestamp"], filas[0])
            horas = (filas[-1][0] - filas[0][0]) / 3600
            fu = Counter(f[9] if len(f) > 9 else None for f in filas)
            fu_txt = ", ".join(f"{k}: {v}" for k, v in fu.most_common(3))
            L.append(f"| {d.get('t', '')} | "
                     f"{d.get('desc', '')} | {len(filas)} | {ini['hora_utc']:%H:%M} | "
                     f"{horas:.1f} | {fu_txt} |")
    claves = Counter(k for _, d in muestra for k in d if k != "trace")
    L += ["", "## Claves de la cabecera", "", "| clave | trazas que la traen |", "|---|---|"]
    L += [f"| {k} | {n} de {len(muestra)} |" for k, n in claves.most_common()]
    L += ["", "## Cada posición del array `trace`", "",
          "| # | campo | unidad | no nulos | tipos vistos | mín | máx | ejemplo |",
          "|---|---|---|---|---|---|---|---|"]
    for i, (nombre, unidad, _) in enumerate(CAMPOS):
        tipos = ", ".join(f"{t} {pct(n, res.filas)}" for t, n in res.tipos[nombre].most_common())
        ej = "objeto (ver abajo)" if nombre == "detalles" else corto(res.ejemplo.get(nombre))
        L.append(f"| {i} | {nombre} | {unidad} | {pct(res.no_nulos[nombre], res.filas)} | "
                 f"{tipos} | {res.minimo.get(nombre, '')} | {res.maximo.get(nombre, '')} | "
                 f"`{ej}` |")
    L += ["", "Longitud de las filas: " +
          ", ".join(f"{k} posiciones: {v}" for k, v in sorted(res.longitudes.items())), ""]
    if res.intervalos:
        iv = sorted(res.intervalos)
        L.append(f"Intervalo entre puntos consecutivos: mediana {statistics.median(iv):.1f} s, "
                 f"p90 {iv[int(0.9 * (len(iv) - 1))]:.1f} s, máx {iv[-1]:.0f} s.")
    L += ["", "## Flags (posición 6)", "", "| flag | filas | % |", "|---|---|---|"]
    for bit, nombre in FLAGS.items():
        L.append(f"| {bit} · {nombre} | {res.flags[nombre]} | {pct(res.flags[nombre], res.filas)} |")
    L += ["", "## Fuente de la posición (posición 9)", "", "| fuente | filas | % |", "|---|---|---|"]
    for f, n in res.fuentes.most_common():
        L.append(f"| {f} | {n} | {pct(n, res.filas)} |")
    L += ["", "## Objeto de detalles (posición 8)", "",
          f"Aparece en {res.con_detalles} filas ({pct(res.con_detalles, res.filas)}). "
          "Claves y % de esos objetos que las traen:", "",
          "| clave | % |", "|---|---|"]
    for k, n in res.claves_detalles.most_common():
        L.append(f"| {k} | {pct(n, res.con_detalles)} |")
    L += ["", "## Campos de calidad GPS / integridad (dentro de detalles)", "",
          "| campo | valores (nº de objetos) |", "|---|---|"]
    for c in CALIDAD:
        vals = ", ".join(f"{k}: {v}" for k, v in sorted(res.calidad[c].items(), key=lambda x: orden(x[0])))
        L.append(f"| {c} | {vals or '— no aparece —'} |")
    if res.ejemplo_detalles:
        fila = list(res.ejemplo_detalles)
        fila[8] = {k: v for k, v in fila[8].items() if k not in PRIVADOS}
        L += ["", "## Fila real completa con detalles (sin flight/squawk)", "", "```json",
              json.dumps(fila, ensure_ascii=False, indent=1), "```"]
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspecciona una muestra de trazas de adsb.lol")
    ap.add_argument("--dia", help="AAAA-MM-DD (por defecto, el último descargado)")
    ap.add_argument("-n", type=int, default=8, help="nº de trazas (por defecto 8)")
    ap.add_argument("--semilla", type=int, default=1, help="semilla del azar (reproducible)")
    ap.add_argument("--md", type=Path, help="escribe el resumen en este .md")
    args = ap.parse_args()

    raw = DATA_DIR / "raw"
    dia = raw / args.dia if args.dia else ultimo_dia(raw)
    rutas = listar_trazas(dia / "traces")
    if not rutas:
        sys.exit(f"ERROR: no hay trace_full_*.json en {dia / 'traces'}")
    elegidas = sorted(random.Random(args.semilla).sample(rutas, min(args.n, len(rutas))))
    print(f"Día {dia.name}: {len(rutas)} trazas, abro {len(elegidas)} (semilla {args.semilla})")

    res, muestra = Resumen(), []
    for ruta in elegidas:
        d = leer_traza(ruta)
        imprimir_traza(ruta, d)
        res.anadir(d)
        muestra.append((ruta, d))

    print("=" * 78)
    print(f"RESUMEN de {res.filas} filas")
    for nombre in NOMBRES:
        print(f"  {nombre:<11} no nulos {pct(res.no_nulos[nombre], res.filas):>8}  "
              f"tipos {dict(res.tipos[nombre])}")
    print(f"  flags: {dict(res.flags)}")
    print(f"  fuentes: {dict(res.fuentes)}")
    print(f"  filas con detalles: {res.con_detalles}; claves: "
          f"{sorted(res.claves_detalles)}")
    for c in CALIDAD:
        print(f"  {c:<9} {dict(sorted(res.calidad[c].items(), key=lambda x: orden(x[0])))}")

    if args.md:
        destino = args.md if args.md.is_absolute() else RAIZ / args.md
        destino.write_text(a_markdown(res, muestra, dia, args.semilla, len(rutas)),
                           encoding="utf-8")
        print(f"\nEscrito {destino}")


if __name__ == "__main__":
    main()
