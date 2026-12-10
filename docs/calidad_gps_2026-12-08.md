# Calidad GPS por zonas · día 2026-12-08

Generado con `python src/calidad_gps.py --dia 2026-12-08 --md ...` sobre 73078 de 73078 trazas (0 ficheros ilegibles). Explicación de los campos y del criterio en [calidad_gps.md](calidad_gps.md).

Filtro: filas con objeto `detalles`, fuente `adsb_icao`, en vuelo y dentro de la zona. **Degradado** = ADS-B v2 con NIC < 7 o NACp < 8. **Perdido** = NIC 0 y NACp 0 a la vez.

## Zonas

| zona | descripción | lat | lon |
|---|---|---|---|
| espana | España peninsular y Baleares | 36.0 a 43.8 | -9.5 a 3.4 |
| baltico | Mar Báltico y países ribereños del sur y este | 53.5 a 60.5 | 13.0 a 30.0 |

## Resumen

| indicador | espana | baltico |
|---|---|---|
| aeronaves con calidad GPS | 2237 | 823 |
| objetos con calidad GPS | 462836 | 142536 |
| de ellos ADS-B v2 | 459609 (99.3 %) | 140409 (98.5 %) |
| objetos v2 degradados | 2621 (0.6 %) | 5694 (4.1 %) |
| objetos v2 perdidos (NIC 0 y NACp 0) | 958 (0.2 %) | 1790 (1.3 %) |
| aeronaves con algún objeto degradado | 58 (2.6 %) | 375 (45.6 %) |

## Distribución de `version` (% de los objetos de cada zona)

| version | espana | baltico |
|---|---|---|
| 0 | 0.4 % | 0.4 % |
| 1 | <0.1 % | 0.9 % |
| 2 | 99.5 % | 98.7 % |

## Distribución de `nic` (% de los objetos de cada zona)

| nic | espana | baltico |
|---|---|---|
| 0 | 0.4 % | 2.5 % |
| 1 |  | <0.1 % |
| 2 | <0.1 % | <0.1 % |
| 3 | <0.1 % | 0.1 % |
| 4 | <0.1 % | 0.2 % |
| 5 | <0.1 % | 0.3 % |
| 6 | 0.2 % | 1.0 % |
| 7 | 7.0 % | 3.1 % |
| 8 | 84.6 % | 81.4 % |
| 9 | 7.1 % | 8.4 % |
| 10 | 0.5 % | 2.7 % |
| 11 | 0.1 % | 0.2 % |

## Distribución de `nac_p` (% de los objetos de cada zona)

| nac_p | espana | baltico |
|---|---|---|
| 0 | 0.4 % | 1.5 % |
| 1 | <0.1 % | <0.1 % |
| 2 |  | <0.1 % |
| 3 | <0.1 % | <0.1 % |
| 4 |  | <0.1 % |
| 5 |  | <0.1 % |
| 6 | <0.1 % | 0.1 % |
| 7 | <0.1 % | 0.3 % |
| 8 | 8.4 % | 4.4 % |
| 9 | 56.0 % | 43.9 % |
| 10 | 18.4 % | 27.5 % |
| 11 | 16.7 % | 22.3 % |

## Distribución de `sil` (% de los objetos de cada zona)

| sil | espana | baltico |
|---|---|---|
| 0 | 0.5 % | 2.1 % |
| 1 | 0.2 % | 0.2 % |
| 2 | 0.4 % | 0.3 % |
| 3 | 98.9 % | 97.4 % |

## Distribución de `sil_type` (% de los objetos de cada zona)

| sil_type | espana | baltico |
|---|---|---|
| perhour | 99.9 % | 98.9 % |
| persample |  | <0.1 % |
| unknown | 0.1 % | 1.0 % |

## Distribución de `rc` (% de los objetos de cada zona)

| rc | espana | baltico |
|---|---|---|
| 0 | 0.4 % | 2.3 % |
| 8 | 0.1 % | 0.2 % |
| 25 | 0.5 % | 2.7 % |
| 75 | 7.1 % | 8.5 % |
| 186 | 84.6 % | 81.3 % |
| 371 | 7.0 % | 3.2 % |
| 556 | <0.1 % | 0.5 % |
| 926 | 0.2 % | 0.5 % |
| 1112 | <0.1 % | <0.1 % |
| 1852 | <0.1 % | 0.3 % |
| 3704 | <0.1 % | 0.2 % |
| 7408 | <0.1 % | 0.1 % |
| 14816 | <0.1 % | 0.1 % |
| 18520 | <0.1 % | <0.1 % |
| 37040 |  | <0.1 % |

## Objetos v2 degradados por hora UTC (% de los objetos v2 de esa hora)

| hora | espana | baltico |
|---|---|---|
| 00 | 0.3 % | 14.0 % |
| 01 | 0.0 % | 16.1 % |
| 02 | 0.0 % | 14.3 % |
| 03 | 0.0 % | 15.8 % |
| 04 | <0.1 % | 7.5 % |
| 05 | 2.6 % | 3.6 % |
| 06 | 0.1 % | 2.4 % |
| 07 | 0.3 % | 1.0 % |
| 08 | <0.1 % | 2.3 % |
| 09 | 0.3 % | 2.1 % |
| 10 | 1.4 % | 2.3 % |
| 11 | 0.9 % | 3.4 % |
| 12 | 0.5 % | 5.2 % |
| 13 | 0.9 % | 5.8 % |
| 14 | 1.6 % | 4.4 % |
| 15 | 1.2 % | 2.8 % |
| 16 | 0.7 % | 2.5 % |
| 17 | <0.1 % | 3.2 % |
| 18 | <0.1 % | 2.3 % |
| 19 | 0.0 % | 2.7 % |
| 20 | <0.1 % | 7.9 % |
| 21 | <0.1 % | 7.7 % |
| 22 | <0.1 % | 9.2 % |
| 23 | 0.0 % | 11.9 % |
