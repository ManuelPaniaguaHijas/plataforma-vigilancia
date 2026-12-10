# Formato de las trazas de adsb.lol (readsb `trace_full`)

Paso 1.1.3. Referencia: `README-json.md` del proyecto readsb (wiedehopf), sección *trace jsons*.
Los porcentajes y ejemplos reales de un día concreto están en
[ejemplos_trazas.md](ejemplos_trazas.md) (generado con `src/inspeccionar_trazas.py`).
El código que decodifica este formato está en `src/trazas.py`.

## Ficheros

- Ruta: `DATA_DIR/raw/AAAA-MM-DD/traces/<xx>/trace_full_<icao>.json`, donde `<xx>` son
  los **2 últimos** caracteres hexadecimales del ICAO (reparte ~73 000 ficheros en 256 carpetas).
- Un fichero = una aeronave durante todo el día (puede incluir varios vuelos).
- Aunque la extensión es `.json`, el contenido viene **comprimido en gzip**
  (empieza por los bytes `1f 8b`). Se abre con `gzip.decompress` + `json.loads`;
  `leer_traza()` detecta ambos casos. No se descomprime en disco (criterio de espacio).

## Cabecera (claves de primer nivel)

| clave | tipo | significado |
|---|---|---|
| `icao` | texto | dirección de 24 bits en hexadecimal (`3443c5`). Si empieza por `~`, no es una dirección ICAO real (TIS-B u otra no ICAO) |
| `timestamp` | número (s) | **marca de tiempo base**, Unix en segundos. Hora de cada punto = `timestamp + trace[i][0]` |
| `trace` | lista de listas | un elemento por posición recibida (ver tabla siguiente) |
| `r` | texto | matrícula (de la base de datos; puede faltar) |
| `t` | texto | tipo ICAO de aeronave, p. ej. `A320`, `B738` (puede faltar) |
| `desc` | texto | descripción del tipo, p. ej. `AIRBUS A-320` (puede faltar) |
| `dbFlags` | entero (bits) | 1 = militar, 2 = interesante, 4 = PIA, 8 = LADD (puede faltar) |
| `ownOp`, `year` | texto | operador/propietario y año de fabricación, si la base de datos los tiene |
| `noRegData` | booleano | `true` si la base de datos no tiene matrícula/tipo para ese ICAO |
| `version` | texto | versión de **readsb** que generó el fichero (p. ej. `readsb 3.16.15`). No confundir con `version` dentro de `detalles` (versión ADS-B) |

## Cada fila del array `trace`

| # | nombre (en `src/trazas.py`) | unidad | significado | nulo / valores especiales |
|---|---|---|---|---|
| 0 | `desfase` | s | segundos desde `timestamp` (decimal) | nunca |
| 1 | `lat` | grados | latitud WGS-84 | nunca |
| 2 | `lon` | grados | longitud WGS-84 | nunca |
| 3 | `alt_baro` | ft | altitud barométrica (presión estándar 1013,25 hPa) | `"ground"` si está en tierra, o `null` |
| 4 | `gs` | kt | velocidad sobre el suelo | `null` |
| 5 | `track` | grados | rumbo sobre el suelo; **en tierra es el rumbo verdadero** | `null` |
| 6 | `flags` | bits | 1 = posición vieja (sin posición en los 20 s previos) · 2 = empieza un tramo nuevo (separa aterrizaje y despegue) · 4 = la velocidad vertical es geométrica · 8 = la altitud es geométrica | 0 si no hay ninguno |
| 7 | `vrate` | ft/min | velocidad vertical (barométrica salvo flag 4) | `null` |
| 8 | `detalles` | objeto | campos extra con el formato de `aircraft.json` (callsign `flight`, `squawk`, `category`, `nic`, `nac_p`, `sil`, `gva`, `sda`, `version`…). **Solo aparece en algunas filas** (cuando cambian o periódicamente) | `null` en la mayoría |
| 9 | `fuente` | texto | origen de esta posición: `adsb_icao` (ADS-B propio), `adsb_icao_nt` (ADS-B de un equipo sin transpondedor, p. ej. vehículo de pista), `mlat` (multilateración), `tisb_*`, `adsr_*`, `adsc`, `mode_s`, `other`… | `null` (ficheros de antes de 2022) |
| 10 | `alt_geom` | ft | altitud geométrica (GNSS, sobre el elipsoide WGS-84) | `null` |
| 11 | `vrate_geom` | ft/min | velocidad vertical geométrica | `null` |
| 12 | `ias` | kt | velocidad indicada | `null` |
| 13 | `roll` | grados | alabeo | `null` |

Las posiciones 9–13 existen en ficheros de 2022 en adelante; antes las filas tienen 9 elementos
(`decodificar_punto` rellena las que faltan con `None`).

Ejemplo (sintético, mismo formato):

```text
[12.5, 40.4721, -3.5626, 3500, 160.2, 182.0, 10, -704, {...}, "adsb_icao", 3650, -690, 150, -1.2]
 │     │        │        │     │      │      │   │     │      │            │     │     │    └ roll
 │     │        │        │     │      │      │   │     │      │            │     │     └ ias
 │     │        │        │     │      │      │   │     │      │            │     └ vrate geométrica
 │     │        │        │     │      │      │   │     │      │            └ altitud geométrica
 │     │        │        │     │      │      │   │     │      └ fuente
 │     │        │        │     │      │      │   │     └ detalles (nic, nac_p, sil...)
 │     │        │        │     │      │      │   └ vrate
 │     │        │        │     │      │      └ flags = 2 + 8 → tramo nuevo + alt geométrica
 │     │        │        │     │      └ track
 │     │        │        │     └ gs
 │     │        │        └ alt barométrica
 │     │        └ lon
 │     └ lat
 └ desfase → hora = timestamp + 12.5
```

## Campos de calidad GPS dentro de `detalles` (los que interesan en la subfase 1.1)

| campo | qué mide | lectura rápida |
|---|---|---|
| `version` | versión ADS-B del transpondedor (0, 1, 2) | en v0 los campos de calidad no son fiables/comparables |
| `nic` | Navigation Integrity Category: radio de contención de la posición | 0 = desconocido; cuanto más alto, mejor (8 ≈ < 0,1 NM) |
| `rc` | radio de contención en metros (derivado de `nic`) | más pequeño = mejor |
| `nac_p` | Navigation Accuracy Category – posición: error estimado (EPU) | 0 = desconocido; 8 ≈ < 93 m, 9 ≈ < 30 m, 10 ≈ < 10 m, 11 ≈ < 3 m |
| `nac_v` | precisión de la velocidad | 0 = desconocida |
| `sil` / `sil_type` | Source Integrity Level: probabilidad de superar `rc` sin avisar (por hora o por muestra) | 3 = la mejor (≤ 1e-7) |
| `gva` | Geometric Vertical Accuracy | 2 ≈ < 45 m |
| `sda` | System Design Assurance | 2–3 en aviación comercial |
| `nic_baro` | si la altitud barométrica está verificada | 0/1 |

**Por qué importa:** una caída simultánea de `nic`/`nac_p` (a 0 o valores bajos) en muchas
aeronaves de la misma zona es la señal típica de interferencia GNSS (jamming/spoofing).
Ese es el indicador que se usará en las siguientes subfases.
Explicación completa, umbrales y comparación España/Báltico en [calidad_gps.md](calidad_gps.md) (paso 1.1.4).

## Qué muestran los datos reales (2026-12-08, 10 trazas, 12 368 filas)

Detalle completo en [ejemplos_trazas.md](ejemplos_trazas.md).

- Todas las filas tienen 14 posiciones (ficheros posteriores a 2022). `desfase`, `lat` y `lon` nunca son nulos.
- La altitud es `"ground"` en el 5 % de las filas: hay que separarla antes de hacer cálculos numéricos.
- Puntos cada ~5 s de mediana (p90 ≈ 20 s). Los huecos de horas son pausas entre vuelos.
- `detalles` aparece solo en el **25 %** de las filas. La calidad GPS de los demás puntos es la del último objeto recibido.
- El **22 %** de los objetos `detalles` es de ADS-B **versión 0**; en esos casos `sil_type` es `unknown` y NIC/NACp no se pueden comparar con v2.
- La calidad es buena casi siempre: `nac_p` 8–10 y `nic` 8 (rc = 186 m). Los valores 0 son raros, y son precisamente los que interesan.
- Fuente: prácticamente todo es `adsb_icao`. En esta muestra no aparece `mlat`, pero hay que filtrarla en los análisis de calidad GPS.
- Flags: `posicion_vieja` 2,4 % (suele aparecer al principio de un tramo), `vrate_geometrica` 18,5 %, `alt_geometrica` 0 %.
