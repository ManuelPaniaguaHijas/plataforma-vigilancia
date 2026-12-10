# Indicadores de calidad GPS en ADS-B: NIC, NACp y SIL

Paso 1.1.4. Datos reales del 2026-12-08 en [calidad_gps_2026-12-08.md](calidad_gps_2026-12-08.md)
(generado con `src/calidad_gps.py`). Formato de las trazas en [formato_trazas.md](formato_trazas.md).

## En dos frases: ¿qué es "GPS degradado"?

> Un avión con ADS-B versión 2 tiene el GPS degradado cuando, en vuelo, anuncia **NIC < 7**
> (radio de contención ≥ 0,2 NM ≈ 370 m) o **NACp < 8** (error estimado ≥ 93 m); lo normal en
> un avión comercial es NIC 8 y NACp 9–11, y NIC = NACp = 0 significa que ha perdido el GPS.
> Un avión aislado con valores bajos puede ser una avería, pero si muchos aviones de la misma
> zona y hora bajan a la vez, es el rastro típico de una interferencia GNSS (SIL no sirve para
> verlo, porque es fijo de la instalación).

## Los tres indicadores

El avión calcula su posición (GNSS, a veces combinada con inercial) y la emite por ADS-B junto
con lo buena que **cree** que es. Lo hace con tres números independientes:

| indicador | pregunta que responde | depende de | ¿cambia en vuelo? |
|---|---|---|---|
| **NACp** (Navigation Accuracy Category – position) | ¿Cuánto me equivoco normalmente? Error al 95 % (EPU) | satélites visibles, geometría, interferencias | sí, en tiempo real |
| **NIC** (Navigation Integrity Category) | ¿Hasta dónde puedo equivocarme sin que salte la alarma? Radio de contención Rc | protección de integridad del receptor (RAIM/SBAS) | sí, en tiempo real |
| **SIL** (Source Integrity Level) | ¿Con qué probabilidad me salgo de Rc sin avisar? | diseño certificado del receptor | **no**: es fijo de la instalación |

Analogía: NACp es "suelo acertar a 10 m", NIC es "te garantizo que no me desvío más de 186 m" y
SIL es "y esa garantía falla menos de una vez cada 10 millones de horas".

### NACp (error estimado, EPU al 95 %)

| NACp | EPU | | NACp | EPU |
|---|---|---|---|---|
| 0 | ≥ 10 NM o desconocido | | 6 | < 0,3 NM (556 m) |
| 1 | < 10 NM | | 7 | < 0,1 NM (185 m) |
| 2 | < 4 NM | | **8** | **< 0,05 NM (93 m)** ← mínimo exigido por FAA y EASA donde ADS-B es obligatorio (con NIC ≥ 7 y SIL 3) |
| 3 | < 2 NM | | 9 | < 30 m |
| 4 | < 1 NM | | 10 | < 10 m |
| 5 | < 0,5 NM | | 11 | < 3 m |

### NIC (radio de contención Rc)

readsb ya traduce el NIC a metros en el campo `rc`.

| NIC | Rc | `rc` en los datos (m) |
|---|---|---|
| 0 | desconocido | 0 |
| 1 | < 20 NM | 37040 |
| 2 | < 8 NM | 14816 |
| 3 | < 4 NM | 7408 |
| 4 | < 2 NM | 3704 |
| 5 | < 1 NM | 1852 |
| 6 | < 0,6 / 0,5 / 0,3 NM (según los bits suplementarios) | 1112 / 926 / 556 |
| **7** | **< 0,2 NM** | **371** |
| 8 | < 0,1 NM | 186 |
| 9 | < 75 m | 75 |
| 10 | < 25 m | 25 |
| 11 | < 7,5 m | 8 |

Por eso en los datos aparecen exactamente esos valores de `rc` y no otros.

### SIL (y `sil_type`)

| SIL | probabilidad de superar Rc sin avisar |
|---|---|
| 0 | desconocida o > 1e-3 |
| 1 | ≤ 1e-3 |
| 2 | ≤ 1e-5 |
| 3 | ≤ 1e-7 |

`sil_type` dice si esa probabilidad es **por hora** (`perhour`, lo habitual) o **por muestra**
(`persample`). En v0 no existe y readsb pone `unknown`.

### Otros campos del mismo objeto

- `version`: versión ADS-B (DO-260 = 0, DO-260A = 1, DO-260B = 2). En v0 el avión no emite
  NIC/NACp sino NUCp, y readsb los aproxima: **no se comparan**. Por eso el criterio usa solo v2.
- `nac_v` (precisión de la velocidad), `gva` (precisión vertical), `sda` (garantía de diseño),
  `nic_baro` (altitud barométrica verificada). Útiles más adelante, no para el indicador básico.

## Jamming y spoofing: qué se ve en NIC y NACp

- **Jamming** (ruido que tapa la señal GNSS): el receptor pierde satélites, NACp y NIC bajan,
  muchas veces hasta 0. Algunos aviones dejan de emitir posición y solo se ven por mlat.
- **Spoofing** (señal GNSS falsa): depende de si el receptor lo nota.
  - **Si lo nota** (saltos de posición o de reloj, satélites incoherentes que RAIM detecta),
    NIC y NACp también bajan, a menudo hasta 0, y **se confunde con jamming**.
  - **Si no lo nota** (la señal falsa se superpone poco a poco a la real), sigue anunciando
    NIC 8 y NACp 10 con una posición falsa y **NIC/NACp no ven nada**.
- Conclusión: este indicador mide que el GNSS está **perturbado**, no qué tipo de ataque es.
  Para distinguirlos harán falta pruebas que no dependan de lo que el avión dice de sí mismo:
  comparar con mlat, la altitud barométrica frente a la geométrica, saltos de posición
  imposibles o muchos aviones en el mismo punto falso (subfases siguientes).

## Qué muestran los datos (2026-12-08, día completo, 73 078 trazas)

Filtro: filas con `detalles`, fuente `adsb_icao`, en vuelo, ADS-B v2.

| | España | Báltico |
|---|---|---|
| aeronaves con calidad GPS | 2237 | 823 |
| objetos v2 degradados | 0,6 % | 4,1 % |
| objetos v2 con GPS perdido (NIC 0 y NACp 0) | 0,2 % | 1,3 % |
| **aeronaves con algún objeto degradado** | **2,6 %** | **45,6 %** |
| peor hora (UTC) | 05 h: 2,6 % | 01 h: 16,1 % |

- **El indicador separa claramente las zonas**: casi la mitad de los aviones que cruzan el
  Báltico anuncian en algún momento GPS degradado, frente al 2,6 % sobre España.
- En el Báltico la degradación es **mayor de noche** (14–16 % de 00 a 03 UTC, 2–3 % a mediodía).
  Puede ser que la interferencia varíe con la hora o que de noche vuelen otras rutas; habrá que
  mirarlo con mapas en las subfases siguientes.
- **SIL casi no cambia** (SIL 3 en el 97–99 % de ambos lados): confirma que no sirve para detectar
  interferencias. El poco SIL 0 del Báltico viene sobre todo de objetos v0/v1 y de algunos
  equipos v2 que ponen SIL 0 cuando pierden el GPS (NIC 0): no aporta nada que NIC no diga ya.
- Lo normal en ambas zonas: NIC 8 (Rc 186 m) en más del 80 % y NACp 9–11.
- En España los degradados se concentran en pocos aviones y horas sueltas (averías o equipos
  concretos); en el Báltico están repartidos entre cientos de aviones a la vez.

## Cuidado al interpretar

- `detalles` no llega en todas las filas: llega **cuando algo cambia** o periódicamente. Por eso
  los cambios de calidad salen sobrerrepresentados en el % de **objetos**. El % de **aeronaves**
  afectadas es más robusto (es lo que usa gpsjam.org, con umbrales de 2 % y 10 %).
- Las zonas son rectángulos aproximados. El del Báltico incluye tierra (Polonia, Lituania, etc.).
- Un NACp bajo indica degradación, **no prueba** jamming ni dice quién lo causa. El análisis es
  siempre agregado por zona y hora, sin señalar aviones concretos.
