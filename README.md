# Tennis History - Base de Datos Historica de Tenis ATP

Proyecto Python completo: descarga, procesa, analiza y exporta todos los
partidos ATP de la historia (1968-2026) con estadisticas avanzadas.

## Fuentes de datos

| Fuente | Datos | Cobertura |
|--------|-------|-----------|
| TennisMyLife (stats.tennismylife.org) | Partidos ATP con stats de saque | 1968-2026, ~199.000 partidos |
| Match Charting Project (JeffSackmann) | Stats avanzadas punto a punto | ~7.500 partidos charteados |

## Instalacion

```bash
pip install pandas numpy xlsxwriter openpyxl
```

## Ejecucion completa (en orden)

```bash
# 1. Descargar datos ATP 1968-2026 (~130 MB, 2-3 min)
python 01_download_data.py

# 2. Descargar Match Charting Project (~230 MB, 2-3 min)
python 06_download_mcp.py

# 3. Cruzar ambas fuentes (genera data/merged/)
python 07_merge_mcp.py

# 4. Exportar a Excel por torneo
python 04_export_by_tournament.py --level G --format excel
python 04_export_by_tournament.py --level M --format excel
python 04_export_by_tournament.py --summary
```

## Consultas rapidas

```bash
python 05_query.py player "Novak Djokovic"
python 05_query.py player "Rafael Nadal" --level G --surface Clay
python 05_query.py h2h "Djokovic" "Nadal"
python 05_query.py tournament "Wimbledon"
python 05_query.py tournament "Roland Garros" --year 2024
python 05_query.py top-titles --level G --n 20
python 05_query.py top-aces --n 20
python 05_query.py win-pct --n 20
python 05_query.py year 2024
python 05_query.py search "Alcaraz"
```

## Archivos del proyecto

| Script | Funcion |
|--------|---------|
| 01_download_data.py | Descarga ATP 1968-2026 desde TennisMyLife |
| 02_load_data.py | Carga y limpia los CSV (usado por el resto) |
| 03_stats_engine.py | Motor de estadisticas |
| 04_export_by_tournament.py | Exporta a Excel/CSV por torneo |
| 05_query.py | Consultas rapidas por linea de comandos |
| 06_download_mcp.py | Descarga Match Charting Project |
| 07_merge_mcp.py | Cruza ATP + MCP (71 columnas avanzadas) |

## Estructura generada

```
data/
  atp/       <- CSVs de partidos ATP (199.000+ partidos)
  mcp/       <- Match Charting Project (14 archivos de stats)
  merged/    <- Datos cruzados
    atp_merged.csv           <- Todo junto (~75 MB)
    grandslams_con_mcp.xlsx  <- Grand Slams con stats avanzadas
    cobertura_mcp.csv        <- % de cobertura MCP por torneo
output/
  Australian_Open.xlsx  <- Un Excel por torneo (pestana por ano)
  Wimbledon.xlsx
  resumen_global.xlsx   <- Rankings historicos
  ...
```

## Columnas MCP (71 stats avanzadas)

- **mcp_ov_***: winners, errores no forzados (por derecha/reves), puntos de resto
- **mcp_srv_***: saques no devueltos, errores forzados, direccion (ancho/cuerpo/T)
- **mcp_srvdir_***: direccion exacta de cada saque por lado (deuce/ventaja)
- **mcp_retdepth_***: profundidad del resto (corto vs profundo)
- **mcp_retout_***: resultado tras el resto
- **mcp_kpsrv_*** / **mcp_kpret_***: rendimiento en break points
- **mcp_net_***: puntos en la red
- **mcp_shots_***: tipos de golpe
- **mcp_snv_***: serve and volley
- **mcp_rally_***: estadisticas de rally

## Atribucion

- Datos ATP: TennisMyLife (stats.tennismylife.org)
- Match Charting Project: Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0)
  Attribution required. Non-commercial use only.
