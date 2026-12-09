"""Tests sin red del paso 1.1.2 (URLs, rutas seguras y lectura de trozos)."""
import datetime as dt
import importlib.util
import io
import tarfile
from pathlib import Path

_RUTA = Path(__file__).resolve().parent.parent / "src" / "descargar_dia.py"
_spec = importlib.util.spec_from_file_location("descargar_dia", _RUTA)
dd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dd)


def test_url_trozo():
    url = dd.url_trozo(dt.date(2026, 12, 8), "aa")
    assert url == ("https://github.com/adsblol/globe_history_2026/releases/download/"
                   "v2026.12.08-planes-readsb-prod-0/v2026.12.08-planes-readsb-prod-0.tar.aa")


def test_ruta_destino_filtra_y_protege(tmp_path):
    assert dd.ruta_destino("./traces/ab/trace_full_4ca2ab.json", tmp_path) is not None
    assert dd.ruta_destino("heatmap/01.bin.ttf", tmp_path) is None
    assert dd.ruta_destino("traces/../../malo.json", tmp_path) is None


def test_extrae_solo_traces_de_tar_partido(tmp_path):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for nombre, datos in [("./traces/ab/trace_full_4ca2ab.json", b"\x1f\x8bxx"),
                              ("./heatmap/00.bin.ttf", b"z" * 5000)]:
            info = tarfile.TarInfo(nombre)
            info.size = len(datos)
            tar.addfile(info, io.BytesIO(datos))
    crudo = buf.getvalue()
    aa, ab = tmp_path / "x.tar.aa", tmp_path / "x.tar.ab"
    aa.write_bytes(crudo[:3000])
    ab.write_bytes(crudo[3000:])

    destino = tmp_path / "dia"
    saltados = dd.extraer_traces([aa, ab], destino)
    ficheros = list(destino.rglob("*.json"))
    assert len(ficheros) == 1 and dd.es_gzip(ficheros[0])
    assert saltados == {"heatmap": 1}
