# Ejemplos reales de trazas · día 2026-12-08

Generado con `python src/inspeccionar_trazas.py --dia 2026-12-08 -n 10 --semilla 1 --md ...`. Muestra de 10 trazas de 73078 (12368 filas). Formato de referencia: [formato_trazas.md](formato_trazas.md).

## Trazas de la muestra

Sin icao, matrícula ni indicativo: criterio del proyecto (no señalar aeronaves concretas).

| tipo (t) | descripción | puntos | inicio UTC | horas | fuentes |
|---|---|---|---|---|---|
| A21N | AIRBUS A-321neo | 132 | 23:37 | 0.1 | adsb_icao: 132 |
| AT76 | ATR-72-600 | 1156 | 01:46 | 14.3 | adsb_icao: 1156 |
| E545 | EMBRAER EMB545 Praetor 500 | 1420 | 13:42 | 10.3 | adsb_icao: 1420 |
| A20N | AIRBUS A-320neo | 2664 | 01:16 | 16.4 | adsb_icao: 2664 |
| A139 | AGUSTA AW-139 | 563 | 10:49 | 8.8 | adsb_icao: 563 |
|  |  | 137 | 13:07 | 9.4 | adsb_icao: 137 |
| FA20 | DASSAULT Falcon 200 | 1706 | 01:24 | 9.3 | adsb_icao: 1706 |
| C172 | CESSNA 172 Skyhawk | 887 | 18:26 | 0.9 | adsb_icao: 887 |
|  |  | 2 | 09:46 | 0.1 | adsb_icao_nt: 2 |
|  |  | 3701 | 00:12 | 23.3 | adsb_icao: 3700, tisb_icao: 1 |

## Claves de la cabecera

| clave | trazas que la traen |
|---|---|
| icao | 10 de 10 |
| version | 10 de 10 |
| timestamp | 10 de 10 |
| r | 7 de 10 |
| t | 7 de 10 |
| dbFlags | 7 de 10 |
| desc | 7 de 10 |
| ownOp | 4 de 10 |
| year | 3 de 10 |
| noRegData | 3 de 10 |

## Cada posición del array `trace`

| # | campo | unidad | no nulos | tipos vistos | mín | máx | ejemplo |
|---|---|---|---|---|---|---|---|
| 0 | desfase | s | 100.0 % | float 100.0 % | 743.93 | 86290.57 | `85072.71` |
| 1 | lat | grados | 100.0 % | float 100.0 % | -37.679077 | 46.838429 | `21.021881` |
| 2 | lon | grados | 100.0 % | float 100.0 % | -108.674492 | 144.846175 | `-86.85482` |
| 3 | alt_baro | ft | 100.0 % | int 94.6 %, str 5.4 % | -150 | 45025 | `1450` |
| 4 | gs | kt | 99.5 % | float 99.5 %, null 0.5 % | 0.0 | 584.0 | `162.3` |
| 5 | track | grados | 98.2 % | float 98.2 %, null 1.8 % | 0.0 | 359.8 | `131.2` |
| 6 | flags | bits | 100.0 % | int 100.0 % | 0 | 7 | `1` |
| 7 | vrate | ft/min | 94.4 % | int 94.4 %, null 5.6 % | -4736 | 5856 | `1728` |
| 8 | detalles | objeto | 25.0 % | null 75.0 %, dict 25.0 % |  |  | `objeto (ver abajo)` |
| 9 | fuente | texto | 100.0 % | str 100.0 % |  |  | `"adsb_icao"` |
| 10 | alt_geom | ft | 94.9 % | int 94.9 %, null 5.1 % | -150 | 47250 | `1550` |
| 11 | vrate_geom | ft/min | 65.4 % | int 65.4 %, null 34.6 % | -12160 | 6400 | `416` |
| 12 | ias | kt | 37.0 % | null 63.0 %, int 37.0 % | 78 | 310 | `171` |
| 13 | roll | grados | 34.8 % | null 65.2 %, float 34.8 % | -28.5 | 28.3 | `-0.2` |

Longitud de las filas: 14 posiciones: 12368

Intervalo entre puntos consecutivos: mediana 5.2 s, p90 19.7 s, máx 30178 s.

## Flags (posición 6)

| flag | filas | % |
|---|---|---|
| 1 · posicion_vieja | 300 | 2.4 % |
| 2 · nuevo_tramo | 19 | 0.2 % |
| 4 · vrate_geometrica | 2282 | 18.5 % |
| 8 · alt_geometrica | 0 | 0.0 % |

## Fuente de la posición (posición 9)

| fuente | filas | % |
|---|---|---|
| adsb_icao | 12365 | >99.9 % |
| adsb_icao_nt | 2 | <0.1 % |
| tisb_icao | 1 | <0.1 % |

## Objeto de detalles (posición 8)

Aparece en 3092 filas (25.0 %). Claves y % de esos objetos que las traen:

| clave | % |
|---|---|
| type | 100.0 % |
| nic | 100.0 % |
| rc | 100.0 % |
| version | 100.0 % |
| sil_type | 100.0 % |
| nac_p | 99.3 % |
| sil | 99.3 % |
| category | 99.2 % |
| track | 98.3 % |
| nac_v | 98.2 % |
| alert | 95.4 % |
| spi | 95.4 % |
| flight | 95.3 % |
| alt_geom | 95.0 % |
| squawk | 94.7 % |
| nav_altitude_mcp | 85.8 % |
| sda | 76.3 % |
| baro_rate | 75.7 % |
| nic_baro | 73.0 % |
| nav_qnh | 72.7 % |
| gva | 72.3 % |
| emergency | 70.1 % |
| geom_rate | 65.6 % |
| true_heading | 41.5 % |
| ias | 37.0 % |
| mach | 37.0 % |
| mag_heading | 37.0 % |
| tas | 34.8 % |
| roll | 34.8 % |
| nav_modes | 32.0 % |
| wd | 31.9 % |
| ws | 31.9 % |
| track_rate | 29.0 % |
| oat | 27.7 % |
| tat | 27.7 % |
| nav_heading | 20.7 % |
| nav_altitude_fms | 6.8 % |

## Campos de calidad GPS / integridad (dentro de detalles)

| campo | valores (nº de objetos) |
|---|---|
| version | 0: 699, 2: 2393 |
| nic | 0: 5, 7: 1, 8: 2835, 9: 251 |
| rc | 0: 4, 75: 251, 186: 2836, 371: 1 |
| nac_p | 0: 1, 8: 701, 9: 591, 10: 1776 |
| nac_v | 1: 604, 2: 2431 |
| sil | 2: 700, 3: 2369 |
| sil_type | perhour: 2426, unknown: 666 |
| gva | 1: 23, 2: 2213 |
| sda | 0: 274, 2: 2086 |
| nic_baro | 0: 221, 1: 2037 |

## Fila real completa con detalles (sin flight/squawk)

```json
[
 85072.71,
 21.021881,
 -86.85482,
 1450,
 162.3,
 131.2,
 1,
 1728,
 {
  "type": "adsb_icao",
  "alt_geom": 1550,
  "track": 131.25,
  "baro_rate": 1728,
  "emergency": "none",
  "nic": 8,
  "rc": 186,
  "version": 0,
  "nac_p": 8,
  "nac_v": 1,
  "sil": 2,
  "sil_type": "perhour",
  "alert": 0,
  "spi": 0
 },
 "adsb_icao",
 1550,
 null,
 null,
 null
]
```
