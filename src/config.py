"""Configuración común del proyecto: lee .env y expone las rutas.

Uso desde cualquier script o notebook:
    from src.config import DATA_DIR
"""
import os
import shutil
from pathlib import Path

from dotenv import load_dotenv

# Raíz del repo = carpeta que contiene src/
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

MIN_FREE_GB = 20  # criterio fijo: no bajar nunca de 20 GB libres


def get_data_dir() -> Path:
    """Devuelve DATA_DIR como ruta absoluta y la crea si no existe."""
    p = Path(os.getenv("DATA_DIR", "data"))
    if not p.is_absolute():
        p = ROOT / p
    p.mkdir(parents=True, exist_ok=True)
    return p


def free_gb(path: Path) -> float:
    """Espacio libre (GiB, como lo muestra Windows) en el disco de 'path'."""
    return shutil.disk_usage(path).free / 1024**3


DATA_DIR = get_data_dir()


if __name__ == "__main__":
    libre = free_gb(DATA_DIR)
    print(f"ROOT     = {ROOT}")
    print(f"DATA_DIR = {DATA_DIR}")
    print(f"Libre    = {libre:.1f} GB")
    if libre < MIN_FREE_GB:
        print(f"AVISO: menos de {MIN_FREE_GB} GB libres. No descargues datos.")