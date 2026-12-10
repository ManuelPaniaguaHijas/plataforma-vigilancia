"""Tests del informe del paso 1.1.3: formato y que no publica identificadores."""
from pathlib import Path

from src.inspeccionar_trazas import Resumen, a_markdown, orden, pct

TRAZA = {
    "icao": "abc123", "r": "EC-XYZ", "t": "A320", "desc": "AIRBUS A-320",
    "ownOp": "OPERADOR SA", "timestamp": 1796688000.0,
    "trace": [
        [0.0, 40.0, -3.0, "ground", 5.0, 90.0, 2, None,
         {"type": "adsb_icao", "flight": "IBE123  ", "squawk": "7000", "nic": 8,
          "nac_p": 10, "version": 2}, "adsb_icao", None, None, None, None],
        [5.0, 40.1, -3.1, 3000, 150.0, 91.0, 0, 640,
         {"type": "adsb_icao", "nic": 8, "nac_p": 9, "version": 2},
         "adsb_icao", 3100, None, None, None],
    ],
}


def _informe() -> str:
    res = Resumen()
    res.anadir(TRAZA)
    return a_markdown(res, [(Path("trace_full_abc123.json"), TRAZA)],
                      Path("2026-12-08"), 1, 1)


def test_informe_no_publica_identificadores():
    md = _informe()
    for dato in ["abc123", "EC-XYZ", "IBE123", "7000", "OPERADOR SA"]:
        assert dato not in md


def test_informe_cuenta_bien():
    md = _informe()
    assert "Muestra de 1 trazas de 1 (2 filas)" in md
    assert "| nac_p | 9: 1, 10: 1 |" in md  # orden numérico, no de texto


def test_pct_y_orden():
    assert pct(1, 12368) == "<0.1 %" and pct(12365, 12368) == ">99.9 %"
    assert pct(1, 4) == "25.0 %" and pct(1, 0) == "-"
    assert sorted([10, 8, "unknown", 9], key=orden) == [8, 9, 10, "unknown"]
