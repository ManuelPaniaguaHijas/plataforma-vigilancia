# Datos de la fase 1: ADS-B de adsb.lol

Paso 1.1.5. Resumen de la subfase 1.1 y base de la sección «Datos» del documento técnico.
Detalle en: [formato de las trazas](formato_trazas.md) · [ejemplos reales](ejemplos_trazas.md) ·
[calidad GPS: NIC, NACp, SIL](calidad_gps.md) · [informe del 2026-12-08](calidad_gps_2026-12-08.md) ·
[registro de descargas](registro_descargas.md).

## 1. Qué es ADS-B y por qué sirve para ver interferencias GNSS

Los aviones con ADS-B emiten cada segundo, en 1090 MHz y sin que nadie se lo pida, su posición
calculada con GNSS (GPS, Galileo…), su altitud, velocidad e identificador. Receptores en tierra
captan esas emisiones. Junto con la posición, el avión dice **lo fiable que cree que es** (campos
NIC y NACp). Si el GNSS se interfiere en una zona, muchos aviones de esa zona anuncian a la vez
una calidad baja. Esa caída colectiva es lo que mide este proyecto: no hace falta ningún receptor
de GNSS propio, los aviones actúan como sensores repartidos.

## 2. Fuente

| | |
|---|---|
| Proveedor | [adsb.lol](https://www.adsb.lol/), red colaborativa de receptores voluntarios; datos sin filtrar |
| Producto | Histórico diario (`globe_history`): volcado de la carpeta `/var/globe_history` del decodificador readsb |
| Dónde | Releases de GitHub `adsblol/globe_history_AAAA`, etiqueta `vAAAA.MM.DD-planes-readsb-prod-0` |
| Entrega | Un `.tar` por día partido en trozos (`.tar.aa`, `.tar.ab`…) |
| Tamaño (2026-12-08) | 3,37 GB descargados → 2,52 GB de `traces/` → 73 078 ficheros (uno por aeronave) |
| Tiempo en el i3 | ~1 min de descarga y ~3 min de extracción |
| Código | `src/descargar_dia.py` |

Cómo se usa en el proyecto (criterio de espacio mínimo):

- Se descarga la instancia `prod-0`. Existen también `prod-1` y `staging-0`; no se mezclan.
- Los trozos se leen encadenados como un solo tar, sin unirlos en disco, y **solo se extrae
  `traces/`**. Después se borran los trozos.
- Se comprueba antes que quedarán al menos 20 GB libres; si no, no se descarga.
- Los datos viven en `DATA_DIR` (fuera de git). Al repo solo van código, documentos y
  estadísticas agregadas.

## 3. Licencia

Los datos de adsb.lol se publican con la **Open Database License (ODbL 1.0)**. Qué implica aquí:

- **Uso libre**, también comercial, con **atribución**: hay que citar a adsb.lol como fuente y su
  licencia en todo lo que se publique a partir de los datos (tablas, mapas, informes).
- **Compartir igual** solo si se publica una *base de datos derivada* (por ejemplo, un Parquet
  con posiciones filtradas): tendría que ir también con ODbL. Las tablas agregadas y los
  gráficos de los informes son *trabajos producidos*: basta la atribución.
- El **código** del repo es MIT; la licencia de los datos no cambia por eso.

Atribución usada en el proyecto:

> Datos ADS-B: © colaboradores de [adsb.lol](https://www.adsb.lol/), con licencia
> [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## 4. Formato (resumen)

Detalle completo en [formato_trazas.md](formato_trazas.md); decodificador en `src/trazas.py`.

- Ruta: `traces/<xx>/trace_full_<icao>.json`, con `<xx>` = 2 últimos caracteres del ICAO.
- Aunque acaben en `.json`, van **comprimidos en gzip**. Se leen en memoria
  (`gzip.decompress` + `json.loads`), sin descomprimir a disco.
- Cada fichero = una aeronave durante un día UTC. Cabecera con `icao`, `timestamp` base y datos
  de registro (`r`, `t`, `desc`, `dbFlags`…). Debajo, el array `trace` con una fila por posición.
- Cada fila tiene 14 posiciones. Hora de cada punto = `timestamp + desfase`.

| # | campo | uso en la fase 1 |
|---|---|---|
| 0 | `desfase` (s) | hora del punto (franjas horarias UTC) |
| 1–2 | `lat`, `lon` | asignar el punto a una zona |
| 3 | `alt_baro` (ft o `"ground"`) | descartar aviones en tierra |
| 8 | `detalles` (objeto o `null`) | **calidad GPS**: `version`, `nic`, `rc`, `nac_p`, `sil` |
| 9 | `fuente` | quedarse solo con `adsb_icao` |
| 10 | `alt_geom` (ft) | reservado para detectar spoofing (baro frente a GNSS) |

Lo que enseñaron los datos reales (2026-12-08):

- Un punto cada ~5 s de mediana (p90 ≈ 20 s).
- `detalles` solo llega en el **25 %** de las filas (cuando algo cambia o periódicamente).
- El 5 % de las altitudes es `"ground"`: hay que separarlas antes de calcular.
- Casi todo es `adsb_icao`. `mlat` y `tisb_*` se excluyen porque su posición no la calcula el
  GNSS del avión.

## 5. Campos de calidad GPS

Explicación completa y tablas de valores en [calidad_gps.md](calidad_gps.md).

| campo | qué es | normal en un comercial | ¿sirve para interferencias? |
|---|---|---|---|
| `nac_p` | error estimado de la posición (EPU, 95 %) | 9–11 (< 30 m) | **sí**, baja con jamming |
| `nic` / `rc` | radio de contención garantizado (`rc` en metros) | 8 (186 m) | **sí**, baja con jamming |
| `sil` | probabilidad de salirse de `rc` sin aviso | 3 | **no**: es fijo de la instalación |
| `version` | versión ADS-B (0, 1, 2) | 2 | filtro: en v0 NIC/NACp son aproximados |

**Limitación clave:** NIC y NACp indican que el GNSS del avión está **perturbado**, pero no
distinguen **jamming** de **spoofing**. Con jamming el receptor pierde satélites y lo anuncia
(NIC/NACp bajan). Con spoofing depende: si el receptor nota la señal falsa, NIC/NACp también
bajan y se confunde con jamming; si no la nota, sigue anunciando NIC 8 y NACp 10 con una
posición falsa y el indicador no ve nada. Para separar ambos casos harán falta indicadores
que no dependan de lo que el avión dice de sí mismo: posición ADS-B frente a mlat, altitud
geométrica frente a barométrica y saltos de posición imposibles (pendiente).

## 6. Criterio de degradación

Se aplica a cada objeto `detalles` que cumple **todo** esto:

1. fuente `adsb_icao`;
2. aeronave en vuelo (`alt_baro` distinto de `"ground"`);
3. ADS-B **versión 2**;
4. posición dentro de una de las zonas de estudio.

| etiqueta | condición |
|---|---|
| **degradado** | `nic < 7` (Rc ≥ 0,2 NM ≈ 370 m) **o** `nac_p < 8` (EPU ≥ 93 m) |
| **perdido** | `nic = 0` **y** `nac_p = 0` |

Los umbrales son el mínimo que exigen FAA y EASA donde ADS-B es obligatorio (NIC ≥ 7,
NACp ≥ 8). Implementado en `src/calidad_gps.py` (`NIC_MIN`, `NACP_MIN`).

La métrica principal es el **% de aeronaves** con al menos un objeto degradado en la zona.
Es más robusta que el % de objetos, porque `detalles` llega con más frecuencia justo cuando la
calidad cambia. Es el mismo enfoque que usa gpsjam.org.

## 7. Resultado de referencia (2026-12-08, día completo)

73 078 trazas, 2 procesos, ~6,5 min en el i3. Informe completo:
[calidad_gps_2026-12-08.md](calidad_gps_2026-12-08.md).

| | España | Báltico |
|---|---|---|
| aeronaves con calidad GPS | 2237 | 823 |
| **aeronaves con GPS degradado** | **2,6 %** | **45,6 %** |
| objetos v2 degradados | 0,6 % | 4,1 % |
| objetos v2 con GPS perdido | 0,2 % | 1,3 % |
| peor hora (UTC, % de objetos v2) | 05 h: 2,6 % | 01 h: 16,1 % |

El indicador separa con claridad una zona sin interferencias conocidas de otra con interferencias
documentadas. Con una muestra de 3000 trazas las cifras salían inestables: hay que procesar el
día completo.

## 8. Limitaciones conocidas

- **Cobertura desigual:** depende de dónde haya receptores voluntarios. Donde no los hay, no
  hay datos (y eso no significa que no haya aviones ni interferencia).
- **Zonas rectangulares aproximadas:** la del Báltico incluye tierra (Polonia, países bálticos…).
- **Un solo día** analizado por ahora. Las conclusiones sobre horas (pico nocturno en el
  Báltico) están sin explicar: puede ser la interferencia o el cambio de rutas.
- **Un valor bajo no prueba jamming:** también puede ser una avería o un equipo concreto. Por eso
  solo se interpretan caídas simultáneas de muchos aviones.
- **Solo instancia `prod-0`:** falta comprobar si `prod-1` aporta aviones distintos.

## 9. Privacidad y uso responsable

- Los informes publicados son **estadísticas agregadas por zona y hora**. No contienen ICAO,
  matrícula ni indicativo, y no siguen ni destacan aeronaves concretas, militares o privadas
  (`dbFlags` no se usa).
- Los datos en bruto no se suben al repo; solo muestras pequeñas con fines de documentación.
