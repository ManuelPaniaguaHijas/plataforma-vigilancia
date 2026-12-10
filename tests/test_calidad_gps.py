"""Tests del paso 1.1.4: zonas, criterio de degradado e informe sin identificadores."""
from src.calidad_gps import a_markdown, analizar_traza, es_degradado, sumar, zona_de


def fila(lat, lon, det, alt=35000, fuente="adsb_icao", desfase=0.0):
    return [desfase, lat, lon, alt, 450.0, 90.0, 0, 0, det, fuente, None, None, None, None]


BUENO = {"version": 2, "nic": 8, "rc": 186, "nac_p": 10, "sil": 3, "sil_type": "perhour"}
MALO = {"version": 2, "nic": 0, "rc": 0, "nac_p": 0, "sil": 3, "sil_type": "perhour"}

TRAZA = {
    "icao": "abc123", "r": "EC-XYZ", "timestamp": 1796688000.0,  # 2026-12-08 00:00 UTC
    "trace": [
        fila(40.4, -3.7, BUENO),                          # España, bueno
        fila(40.5, -3.6, None),                           # sin detalles: no cuenta
        fila(56.0, 21.0, {**MALO, "flight": "IBE123"}, desfase=3600),  # Báltico, perdido, 01 h
        fila(56.1, 21.1, MALO, fuente="mlat"),            # mlat: no cuenta
        fila(56.2, 21.2, MALO, alt="ground"),             # en tierra: no cuenta
        fila(10.0, 10.0, MALO),                           # fuera de zona: no cuenta
        fila(55.0, 20.0, {"version": 0, "nic": 0, "nac_p": 0}),  # v0: cuenta, no se juzga
    ],
}


def test_zonas():
    assert zona_de(40.4, -3.7) == "espana"
    assert zona_de(56.0, 21.0) == "baltico"
    assert zona_de(10.0, 10.0) is None


def test_criterio_degradado():
    assert es_degradado(BUENO) is False
    assert es_degradado(MALO) is True
    assert es_degradado({**BUENO, "nic": 6}) is True      # NIC < 7
    assert es_degradado({**BUENO, "nac_p": 7}) is True    # NACp < 8
    assert es_degradado({**BUENO, "version": 0}) is None  # v0 no se juzga


def test_analizar_traza_filtra_bien():
    r = analizar_traza(TRAZA)
    assert r["espana"]["objetos"] == 1 and r["espana"]["degradados"] == 0
    b = r["baltico"]
    assert b["objetos"] == 2 and b["v2"] == 1
    assert b["degradados"] == 1 and b["perdidos"] == 1 and b["aviones_deg"] == 1
    assert b["horas_deg"][1] == 1


def test_informe_no_publica_identificadores():
    total = {}
    sumar(total, analizar_traza(TRAZA))
    md = a_markdown(total, "2026-12-08", 1, 1, 0)
    for dato in ["abc123", "EC-XYZ", "IBE123"]:
        assert dato not in md
    assert "| objetos v2 degradados | 0 (0.0 %) | 1 (100.0 %) |" in md
