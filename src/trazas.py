"""Paso 1.1.3 · Lectura y decodificación de las trazas de adsb.lol (formato readsb).

Cada fichero traces/xx/trace_full_<icao>.json es JSON comprimido en gzip
(aunque la extensión sea .json). Estructura:

    {"icao": "4ca2ab", "r": "EI-ABC", "t": "B738", "desc": "...",
     "timestamp": 1765152000.0,            # base (Unix, s)
     "trace": [[desfase, lat, lon, alt, gs, track, flags, vrate,
                detalles, fuente, alt_geom, vrate_geom, ias, roll], ...]}

Uso:
    from src.trazas import leer_traza, decodificar_punto
    d = leer_traza(ruta)
    p = decodificar_punto(d["timestamp"], d["trace"][0])
"""
from __future__ import annotations

import datetime as dt
import gzip
import json
from pathlib import Path

# Posición -> (nombre, unidad, descripción). Ver docs/formato_trazas.md
CAMPOS = [
    ("desfase", "s", "segundos desde 'timestamp'"),
    ("lat", "grados", "latitud WGS-84"),
    ("lon", "grados", "longitud WGS-84"),
    ("alt_baro", "ft", "altitud barométrica, 'ground' en tierra o null"),
    ("gs", "kt", "velocidad sobre el suelo o null"),
    ("track", "grados", "rumbo sobre el suelo (en tierra: rumbo verdadero) o null"),
    ("flags", "bits", "1=posición vieja, 2=inicio de tramo, 4=vrate geométrica, 8=alt geométrica"),
    ("vrate", "ft/min", "velocidad vertical o null"),
    ("detalles", "objeto", "campos extra de aircraft.json (nic, nac_p, sil...) o null"),
    ("fuente", "texto", "origen de la posición: adsb_icao, mlat, tisb_*, adsr_*, mode_s..."),
    ("alt_geom", "ft", "altitud geométrica (GNSS) o null"),
    ("vrate_geom", "ft/min", "velocidad vertical geométrica o null"),
    ("ias", "kt", "velocidad indicada o null"),
    ("roll", "grados", "alabeo o null"),
]
NOMBRES = [c[0] for c in CAMPOS]

FLAGS = {1: "posicion_vieja", 2: "nuevo_tramo", 4: "vrate_geometrica", 8: "alt_geometrica"}


def es_gzip(datos: bytes) -> bool:
    return datos[:2] == b"\x1f\x8b"


def leer_traza(ruta: Path | str) -> dict:
    """Abre un trace_full_*.json, esté comprimido en gzip o no."""
    datos = Path(ruta).read_bytes()
    if es_gzip(datos):
        datos = gzip.decompress(datos)
    return json.loads(datos)


def decodificar_flags(flags: int | None) -> list[str]:
    if not flags:
        return []
    return [nombre for bit, nombre in FLAGS.items() if flags & bit]


def decodificar_punto(base: float, punto: list) -> dict:
    """Convierte una fila del array 'trace' en un dict con nombres.

    Las filas antiguas (antes de 2022) tienen 9 posiciones; las que faltan se
    rellenan con None. 'alt_baro' == 'ground' se separa en en_tierra=True.
    """
    fila = list(punto) + [None] * (len(NOMBRES) - len(punto))
    p = dict(zip(NOMBRES, fila))
    p["t"] = base + p["desfase"]
    p["hora_utc"] = dt.datetime.fromtimestamp(p["t"], dt.timezone.utc)
    p["en_tierra"] = p["alt_baro"] == "ground"
    if p["en_tierra"]:
        p["alt_baro"] = None
    p["flags_txt"] = decodificar_flags(p["flags"])
    return p


def listar_trazas(carpeta: Path) -> list[Path]:
    """Todos los trace_full_*.json bajo 'carpeta' (recursivo), ordenados."""
    return sorted(Path(carpeta).rglob("trace_full_*.json"))
