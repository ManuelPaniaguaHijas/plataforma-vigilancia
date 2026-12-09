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

## Estructura
```
src/        código del proyecto
notebooks/  exploración
docs/       documentación técnica
tests/      pruebas (pytest)
data/       datos locales (fuera de git, ruta en DATA_DIR)
```

## Licencia
MIT