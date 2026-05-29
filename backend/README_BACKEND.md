# Backend - Proyecto 9 Metro y homicidios

API REST construida con FastAPI para consumir funciones SQL preparadas en PostgreSQL/PostGIS.

## Requisitos

- Python 3.10 o superior
- PostgreSQL con PostGIS
- Base de datos `proyecto9_metro_homicidios`

## Configuracion

La API lee la conexion desde la variable de entorno `DATABASE_URL`.

Valor por defecto de desarrollo:

```env
DATABASE_URL=postgresql+psycopg://postgres:123456@localhost:5432/proyecto9_metro_homicidios
```

Puedes copiar `.env.example` como `.env` si necesitas ajustar la conexion local.

## Instalacion y ejecucion

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

La API quedara disponible en:

- `http://localhost:8000`
- `http://localhost:8000/docs`

## Endpoints

- `GET /`: mensaje de estado de la API.
- `GET /health`: verifica conexion real con PostgreSQL.
- `GET /stations`: ejecuta `SELECT api.estaciones_geojson();`.
- `GET /homicides`: ejecuta `SELECT api.homicidios_geojson();`.
- `GET /stations/search?q=texto&limit=20`: ejecuta `api.buscar_estaciones(q, limit)`.
- `GET /stations/{station_id}/homicides/count?radius=500`: ejecuta `api.contar_homicidios_estacion(station_id, radius)`.
- `GET /stations/{station_id}/homicides/nearby?radius=500`: ejecuta `api.homicidios_cerca_geojson(station_id, radius)`.

## Notas

- `limit` tiene maximo 50.
- `radius` debe ser positivo y tiene maximo 5000 metros.
- En produccion no uses el usuario `postgres` ni contrasenas visibles en el codigo.
