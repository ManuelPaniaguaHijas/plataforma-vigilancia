# Plataforma de vigilancia aérea y guerra electrónica

Proyecto personal de portfolio: análisis de datos ADS-B abiertos (interferencias
y spoofing GNSS), una plataforma de integración de sensores y un radar pasivo
de solo recepción basado en DVB-T.

## Fases
| Versión | Contenido |
|---|---|
| v0.1 | Datos ADS-B (adsb.lol): mapa de interferencias, spoofing GPS y anomalías |
| v0.2 | Plataforma: formato común de detección, MQTT, PostGIS, dashboard C2, Docker |
| v0.3 | Simulador de radar pasivo DVB-T: ECA, función de ambigüedad, CFAR, Kalman |
| v0.4 | Radar pasivo real validado con ADS-B |
| v1.0 | Multiestático |

## Principios
- **Solo recepción**: el sistema nunca transmite.
- **Estadísticas agregadas por zonas**: no se siguen ni se destacan aeronaves
  militares o privadas concretas.
- Los datos no se suben al repositorio; solo código, documentación y muestras pequeñas.

## Instalación (Windows, Python 3.11)
```powershell
git clone https://github.com/ManuelPaniaguaHijas/plataforma-vigilancia.git
cd plataforma-vigilancia
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```
El script crea `.venv`, instala `requirements.txt`, genera `.env` a partir de
`.env.example`, crea la carpeta de datos (`DATA_DIR`) y pasa los tests.

## Uso (fase 1)
Desde la raíz del repo, con el entorno activado (`.\.venv\Scripts\Activate.ps1`):
```powershell
python src/config.py                                   # rutas y espacio libre
python src/descargar_dia.py 2026-12-08                 # 1.1.2 · descarga un día y extrae traces/
python src/inspeccionar_trazas.py --dia 2026-12-08 -n 10 --md docs/ejemplos_trazas.md   # 1.1.3
python src/calidad_gps.py --dia 2026-12-08 --md docs/calidad_gps_2026-12-08.md          # 1.1.4
python -m pytest -q                                    # tests
```
Documentación: [datos: fuente, licencia y criterio](docs/datos.md) ·
[formato de las trazas](docs/formato_trazas.md) ·
[calidad GPS: NIC, NACp, SIL](docs/calidad_gps.md).

## Estructura
```
src/        código del proyecto
notebooks/  exploración
docs/       documentación técnica
tests/      pruebas (pytest)
data/       datos locales (fuera de git, ruta en DATA_DIR)
```

## Licencia
Código: MIT. Datos ADS-B: © colaboradores de [adsb.lol](https://www.adsb.lol/),
con licencia [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) (ver [docs/datos.md](docs/datos.md)).