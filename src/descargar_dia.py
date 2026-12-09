"""Paso 1.1.2 · Descarga un día (prod) de adsb.lol y extrae solo traces/.

Uso (desde la raíz del repo):
    python src/descargar_dia.py 2026-12-08
    python src/descargar_dia.py 2026-12-08 --keep-tar   # no borra los .tar.aa/.ab

Qué hace:
 1. Construye la URL del release v{AAAA.MM.DD}-planes-readsb-prod-0 en
    github.com/adsblol/globe_history_{AAAA} y localiza los trozos .tar.aa, .tar.ab...
 2. Comprueba el espacio libre: aborta si tras descargar y extraer quedarían < 20 GB.
 3. Descarga los trozos a DATA_DIR/raw/_tar/ (reanudable si se corta).
 4. Lee los trozos encadenados como un único tar (sin unirlos en disco)
    y extrae SOLO traces/ en DATA_DIR/raw/AAAA-MM-DD/traces/.
 5. Borra los trozos y anota tamaños en docs/registro_descargas.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import os
import shutil
import sys
import tarfile
import time
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
GB = 1024**3
MINIMO_LIBRE_GB = 20
SUFIJOS = ["aa", "ab", "ac", "ad", "ae", "af"]


# ---------- utilidades puras (testeadas sin red) ----------

def etiqueta_release(fecha: dt.date, tipo: str = "prod") -> str:
    return f"v{fecha:%Y.%m.%d}-planes-readsb-{tipo}-0"


def url_trozo(fecha: dt.date, sufijo: str, tipo: str = "prod") -> str:
    tag = etiqueta_release(fecha, tipo)
    return (f"https://github.com/adsblol/globe_history_{fecha.year}"
            f"/releases/download/{tag}/{tag}.tar.{sufijo}")


def ruta_destino(nombre_en_tar: str, destino: Path) -> Path | None:
    """Devuelve dónde escribir un miembro del tar, o None si no es de traces/
    o intenta salirse de la carpeta destino (rutas absolutas, '..')."""
    nombre = nombre_en_tar.replace("\\", "/")
    while nombre.startswith("./"):
        nombre = nombre[2:]
    if not nombre.startswith("traces/"):
        return None
    final = (destino / nombre).resolve()
    if destino.resolve() not in final.parents:
        return None
    return final


def leer_data_dir() -> Path:
    """DATA_DIR desde .env (misma variable que src/config.py); por defecto ./data."""
    env = RAIZ / ".env"
    valor = None
    if env.exists():
        for linea in env.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if linea.startswith("DATA_DIR="):
                valor = linea.split("=", 1)[1].strip().strip('"').strip("'")
    ruta = Path(valor) if valor else RAIZ / "data"
    return ruta if ruta.is_absolute() else RAIZ / ruta


def tam_carpeta(p: Path) -> tuple[int, int]:
    n = total = 0
    for f in p.rglob("*"):
        if f.is_file():
            n += 1
            total += f.stat().st_size
    return n, total


# ---------- red ----------

def localizar_trozos(fecha: dt.date, s: requests.Session) -> list[tuple[str, str, int]]:
    trozos = []
    for suf in SUFIJOS:
        url = url_trozo(fecha, suf)
        r = s.head(url, allow_redirects=True, timeout=30)
        if r.status_code == 404:
            break
        r.raise_for_status()
        trozos.append((suf, url, int(r.headers.get("Content-Length", 0))))
    return trozos


def descargar(url: str, destino: Path, tam: int, s: requests.Session) -> None:
    ya = destino.stat().st_size if destino.exists() else 0
    if tam and ya == tam:
        print(f"  {destino.name}: ya descargado, lo salto")
        return
    cab = {"Range": f"bytes={ya}-"} if ya else {}
    with s.get(url, headers=cab, stream=True, timeout=60) as r:
        r.raise_for_status()
        if ya and r.status_code != 206:  # el servidor no admite reanudar
            ya = 0
        modo = "ab" if ya else "wb"
        t0, hecho, aviso = time.time(), ya, ya
        with open(destino, modo) as f:
            for bloque in r.iter_content(chunk_size=1024 * 1024):
                f.write(bloque)
                hecho += len(bloque)
                if hecho - aviso >= 200 * 1024**2:
                    aviso = hecho
                    vel = (hecho - ya) / max(time.time() - t0, 1) / 1024**2
                    pct = f"{100 * hecho / tam:5.1f} %" if tam else ""
                    print(f"  {destino.name}: {hecho / GB:5.2f} GB {pct}  {vel:5.1f} MB/s")
    if tam and destino.stat().st_size != tam:
        sys.exit(f"ERROR: {destino.name} incompleto. Vuelve a lanzar el script (reanuda).")


# ---------- extracción ----------

class TrozosEncadenados(io.RawIOBase):
    """Lee varios ficheros seguidos como si fueran uno (aa + ab + ...)."""

    def __init__(self, rutas: list[Path]):
        self.rutas, self.i, self.f = list(rutas), 0, None

    def readable(self) -> bool:
        return True

    def readinto(self, b) -> int:
        while self.i < len(self.rutas):
            if self.f is None:
                self.f = open(self.rutas[self.i], "rb")
            n = self.f.readinto(b)
            if n:
                return n
            self.f.close()
            self.f, self.i = None, self.i + 1
        return 0

    def close(self) -> None:
        if self.f:
            self.f.close()
        super().close()


def extraer_traces(rutas: list[Path], destino: Path) -> dict[str, int]:
    destino.mkdir(parents=True, exist_ok=True)
    saltados: dict[str, int] = {}
    n = 0
    flujo = io.BufferedReader(TrozosEncadenados(rutas), buffer_size=4 * 1024 * 1024)
    with tarfile.open(fileobj=flujo, mode="r|") as tar:  # modo flujo: sin seek
        for m in tar:
            if not m.isfile():
                continue
            ruta = ruta_destino(m.name, destino)
            if ruta is None:
                top = m.name.lstrip("./").split("/")[0]
                saltados[top] = saltados.get(top, 0) + 1
                continue
            ruta.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(m) as src, open(ruta, "wb") as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
            n += 1
            if n % 10000 == 0:
                print(f"  extraídos {n} ficheros de traces/")
    flujo.close()
    print(f"  extraídos {n} ficheros. Saltados (no traces/): {saltados}")
    return saltados


def es_gzip(p: Path) -> bool:
    with open(p, "rb") as f:
        return f.read(2) == b"\x1f\x8b"


# ---------- principal ----------

def main() -> None:
    ap = argparse.ArgumentParser(description="Descarga un día de adsb.lol (prod)")
    ap.add_argument("fecha", help="AAAA-MM-DD")
    ap.add_argument("--keep-tar", action="store_true", help="no borrar los trozos .tar")
    args = ap.parse_args()
    fecha = dt.date.fromisoformat(args.fecha)

    data = leer_data_dir()
    tar_dir = data / "raw" / "_tar"
    dia_dir = data / "raw" / f"{fecha:%Y-%m-%d}"
    tar_dir.mkdir(parents=True, exist_ok=True)

    s = requests.Session()
    print(f"Release: {etiqueta_release(fecha)}")
    trozos = localizar_trozos(fecha, s)
    if not trozos:
        sys.exit("ERROR: no existe ese release (¿día sin publicar aún?). Prueba otro día.")
    total = sum(t for _, _, t in trozos)
    print(f"Trozos: {[x for x, _, _ in trozos]}  total {total / GB:.2f} GB")

    libre = shutil.disk_usage(data).free
    pico = 2 * total  # tar + extraído, aprox.
    print(f"Libre: {libre / GB:.1f} GB · pico estimado: {pico / GB:.1f} GB")
    if (libre - pico) / GB < MINIMO_LIBRE_GB:
        sys.exit(f"ERROR: quedarían menos de {MINIMO_LIBRE_GB} GB libres. Libera espacio.")

    rutas = []
    t0 = time.time()
    for suf, url, tam in trozos:
        ruta = tar_dir / f"{etiqueta_release(fecha)}.tar.{suf}"
        print(f"Descargando {ruta.name} ({tam / GB:.2f} GB)")
        descargar(url, ruta, tam, s)
        rutas.append(ruta)
    t_desc = time.time() - t0

    print(f"Extrayendo traces/ en {dia_dir}")
    t0 = time.time()
    extraer_traces(rutas, dia_dir)
    t_ext = time.time() - t0

    n, tam_ext = tam_carpeta(dia_dir)
    muestra = next((dia_dir / "traces").rglob("*.json"), None)
    gz = es_gzip(muestra) if muestra else None

    if not args.keep_tar:
        for r in rutas:
            r.unlink()
        print("Trozos .tar borrados.")

    resumen = (f"| {fecha} | {total / GB:.2f} | {tam_ext / GB:.2f} | {n} | "
               f"{'sí' if gz else 'no'} | {t_desc / 60:.0f} | {t_ext / 60:.0f} |")
    reg = RAIZ / "docs" / "registro_descargas.md"
    if not reg.exists():
        reg.write_text(
            "# Registro de descargas de adsb.lol\n\n"
            "| Día | Descarga (GB) | traces/ extraído (GB) | Ficheros | .json en gzip | "
            "Min. descarga | Min. extracción |\n"
            "|---|---|---|---|---|---|---|\n", encoding="utf-8")
    with open(reg, "a", encoding="utf-8") as f:
        f.write(resumen + "\n")

    print("\nRESUMEN")
    print(f"  Descarga: {total / GB:.2f} GB en {t_desc / 60:.1f} min")
    print(f"  traces/: {n} ficheros, {tam_ext / GB:.2f} GB, extracción {t_ext / 60:.1f} min")
    print(f"  ¿Los .json vienen comprimidos en gzip?: {gz}  (ej.: {muestra})")
    print(f"  Libre ahora: {shutil.disk_usage(data).free / GB:.1f} GB")
    print(f"  Anotado en {reg.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
