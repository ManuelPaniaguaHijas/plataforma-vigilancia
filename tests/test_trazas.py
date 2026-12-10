"""Tests del paso 1.1.3 con trazas sintéticas (no necesitan datos descargados)."""
import gzip
import json

from src.trazas import decodificar_flags, decodificar_punto, leer_traza, listar_trazas

BASE = 1765152000.0  # 2025-12-08 00:00:00 UTC
FILA_2022 = [12.5, 40.4721, -3.5626, 3500, 160.2, 182.0, 2 | 8, -704,
             {"type": "adsb_icao", "flight": "IBE3456 ", "nic": 8, "nac_p": 9, "sil": 3},
             "adsb_icao", 3650, -690, 150, -1.2]
FILA_VIEJA = [30.0, 40.47, -3.56, "ground", 5.1, 90.0, 0, None, None]  # 9 posiciones


def _escribir(ruta, datos, comprimir=True):
    crudo = json.dumps(datos).encode()
    ruta.write_bytes(gzip.compress(crudo) if comprimir else crudo)


def test_leer_traza_gzip_y_plano(tmp_path):
    d = {"icao": "3443c5", "timestamp": BASE, "trace": [FILA_2022]}
    _escribir(tmp_path / "a.json", d, comprimir=True)
    _escribir(tmp_path / "b.json", d, comprimir=False)
    assert leer_traza(tmp_path / "a.json") == leer_traza(tmp_path / "b.json") == d


def test_decodificar_punto_completo():
    p = decodificar_punto(BASE, FILA_2022)
    assert p["t"] == BASE + 12.5
    assert p["hora_utc"].strftime("%Y-%m-%d %H:%M:%S") == "2025-12-08 00:00:12"
    assert (p["lat"], p["lon"], p["alt_baro"], p["gs"]) == (40.4721, -3.5626, 3500, 160.2)
    assert p["fuente"] == "adsb_icao" and p["alt_geom"] == 3650 and p["roll"] == -1.2
    assert p["detalles"]["nac_p"] == 9
    assert p["flags_txt"] == ["nuevo_tramo", "alt_geometrica"]
    assert p["en_tierra"] is False


def test_decodificar_fila_vieja_en_tierra():
    p = decodificar_punto(BASE, FILA_VIEJA)
    assert p["en_tierra"] is True and p["alt_baro"] is None
    assert p["fuente"] is None and p["roll"] is None  # rellenado hasta 14 posiciones


def test_flags():
    assert decodificar_flags(0) == [] and decodificar_flags(None) == []
    assert decodificar_flags(1 | 4) == ["posicion_vieja", "vrate_geometrica"]


def test_listar_trazas(tmp_path):
    (tmp_path / "traces" / "c5").mkdir(parents=True)
    (tmp_path / "traces" / "c5" / "trace_full_3443c5.json").write_bytes(b"")
    (tmp_path / "traces" / "c5" / "otro.json").write_bytes(b"")
    assert [p.name for p in listar_trazas(tmp_path)] == ["trace_full_3443c5.json"]
