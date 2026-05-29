# Proyecto 9 - Analisis espacial de homicidios alrededor de estaciones de metro

Aplicacion web academica para consultar y visualizar homicidios ocurridos alrededor de estaciones de metro en Nueva York. El sistema combina PostgreSQL/PostGIS para el procesamiento espacial, FastAPI como API REST y un frontend web con Leaflet para la visualizacion interactiva.

## Caracteristicas

- Mapa interactivo centrado en Nueva York.
- Visualizacion de estaciones de metro en formato GeoJSON.
- Visualizacion de homicidios en formato GeoJSON.
- Busqueda de estaciones con autocompletado.
- Consulta por estacion y radio de influencia.
- Conteo de homicidios dentro del radio seleccionado.
- Resaltado de estacion seleccionada, buffer de busqueda y homicidios cercanos.
- Interfaz responsive, limpia y orientada a presentacion academica.

## Arquitectura

- **PostgreSQL/PostGIS**: almacena los datos espaciales y ejecuta las funciones SQL del esquema `api`.
- **FastAPI**: expone endpoints REST para consumir las funciones SQL.
- **SQLAlchemy + psycopg**: administran la conexion desde Python hacia PostgreSQL.
- **Frontend HTML/CSS/JavaScript**: implementa la interfaz sin frameworks pesados.
- **Leaflet**: renderiza el mapa, capas GeoJSON, marcadores y buffers.

## Estructura del proyecto

```text
proyecto/
|-- backend/
|   |-- main.py
|   |-- database.py
|   |-- requirements.txt
|   |-- Pipfile
|   |-- .env.example
|   `-- README_BACKEND.md
|-- frontend/
|   |-- index.html
|   |-- style.css
|   |-- app.js
|   `-- README_FRONTEND.md
|-- .gitignore
`-- README.md
```

## Requisitos

- Python 3.10 o superior.
- PostgreSQL con PostGIS.
- Base de datos `proyecto9_metro_homicidios`.
- Navegador moderno.
- Conexion a internet para cargar Leaflet desde CDN.

## Base de datos esperada

La aplicacion espera una base de datos PostgreSQL/PostGIS disponible localmente con esta conexion de desarrollo:

```text
host: localhost
port: 5432
database: proyecto9_metro_homicidios
user: postgres
password: 123456
```

El backend consume estas funciones SQL:

```sql
SELECT api.estaciones_geojson();
SELECT api.homicidios_geojson();
SELECT * FROM api.buscar_estaciones(p_texto, p_limite);
SELECT * FROM api.contar_homicidios_estacion(p_station_id, p_radio_metros);
SELECT api.homicidios_cerca_geojson(p_station_id, p_radio_metros);
```

## Configuracion del backend

La conexion se lee desde la variable de entorno `DATABASE_URL`.

Valor por defecto incluido para desarrollo local:

```env
DATABASE_URL=postgresql+psycopg://postgres:123456@localhost:5432/proyecto9_metro_homicidios
```

Si se requiere cambiar la conexion, crear un archivo `.env` dentro de `backend/` tomando como referencia `backend/.env.example`.

## Ejecucion recomendada

La forma recomendada es ejecutar el backend y servir el frontend en dos terminales separadas.

### 1. Iniciar el backend

Desde la raiz del proyecto:

```bash
cd backend
python -m venv .venv
```

Activar el entorno virtual en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activar el entorno virtual en macOS/Linux:

```bash
source .venv/bin/activate
```

Instalar dependencias y levantar FastAPI:

```bash
python -m pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Verificar la API:

- `http://localhost:8000`
- `http://localhost:8000/health`
- `http://localhost:8000/docs`

### 2. Iniciar el frontend

En una segunda terminal, desde la raiz del proyecto:

```bash
cd frontend
python -m http.server 5500
```

Abrir en el navegador:

```text
http://localhost:5500
```

El frontend tambien puede abrirse directamente desde `frontend/index.html`, pero servirlo por `http://localhost:5500` reproduce mejor un entorno web local y evita diferencias entre navegadores con archivos `file://`.

## Uso de la aplicacion

1. Al cargar, el frontend solicita estaciones y homicidios al backend.
2. El mapa muestra las estaciones en azul y los homicidios en rojo.
3. El campo de busqueda permite encontrar estaciones por texto.
4. Al seleccionar una estacion, el mapa se centra en ella.
5. El campo de radio define la distancia de consulta en metros.
6. El boton `Consultar homicidios` ejecuta la consulta espacial.
7. El resultado muestra la estacion, radio, distrito, rutas y total de homicidios.
8. El mapa resalta la estacion seleccionada, el buffer y los homicidios cercanos.
9. El boton `Limpiar consulta` elimina la seleccion y conserva las capas generales.

## Endpoints disponibles

| Metodo | Ruta | Descripcion |
| --- | --- | --- |
| `GET` | `/` | Mensaje simple de estado de la API. |
| `GET` | `/health` | Verifica conexion real con PostgreSQL. |
| `GET` | `/stations` | Devuelve estaciones en GeoJSON. |
| `GET` | `/homicides` | Devuelve homicidios en GeoJSON. |
| `GET` | `/stations/search?q=texto&limit=20` | Busca estaciones por texto. |
| `GET` | `/stations/{station_id}/homicides/count?radius=500` | Cuenta homicidios dentro del radio indicado. |
| `GET` | `/stations/{station_id}/homicides/nearby?radius=500` | Devuelve estacion, buffer y homicidios cercanos en JSON/GeoJSON. |

## Validaciones principales

- `q` es obligatorio en `/stations/search`.
- `limit` tiene valor por defecto `20` y maximo `50`.
- `radius` debe ser entero positivo.
- `radius` tiene maximo `5000` metros.
- Los errores de base de datos se responden con mensajes claros sin exponer trazas internas.

## Flujo tecnico

1. El navegador solicita datos al backend FastAPI.
2. FastAPI ejecuta funciones SQL del esquema `api`.
3. PostgreSQL/PostGIS procesa geometria, radios y resultados espaciales.
4. La base de datos responde objetos JSON y GeoJSON.
5. Leaflet renderiza las capas sobre OpenStreetMap.

## Seguridad

- En produccion no se debe usar el usuario `postgres` para la API.
- En produccion no se deben versionar contrasenas ni variables sensibles.
- La API debe usar un usuario de base de datos con permisos limitados sobre las funciones necesarias del esquema `api`.
- El archivo `.env` esta excluido por `.gitignore`.

## Solucion de problemas

- Si `/health` falla, revisar que PostgreSQL este activo y que `DATABASE_URL` apunte a la base correcta.
- Si el mapa carga pero no muestra datos, verificar que el backend este ejecutandose en `http://localhost:8000`.
- Si el frontend no puede consumir la API, servirlo desde `http://localhost:5500` y revisar que CORS permita ese origen.
- Si las consultas por estacion fallan, confirmar que las funciones del esquema `api` existan y acepten los parametros esperados.
