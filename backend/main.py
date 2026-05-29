from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import engine, parse_json_value, row_to_dict, test_connection


app = FastAPI(
    title="API Proyecto 9 - Metro y homicidios NYC",
    description="API para consultar estaciones de metro, homicidios y analisis espacial con PostGIS.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "null",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StationSearchResult(BaseModel):
    station_id: int | str
    station_name: str | None = None
    borough: str | None = None
    routes: Any = None
    longitude: float | None = None
    latitude: float | None = None


class HomicideCountResponse(BaseModel):
    station_id: int | str
    station_name: str | None = None
    radio_metros: int
    total_homicidios: int


def _database_function_error(resource: str) -> HTTPException:
    return HTTPException(
        status_code=500,
        detail=f"No fue posible obtener {resource}. Verifica la conexion y que la funcion SQL responda correctamente.",
    )


def _first_value(row: dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in row and row[key] is not None:
            return row[key]
    return default


def _station_id_candidates(station_id: str) -> list[int | str]:
    candidates: list[int | str] = []
    if station_id.isdigit():
        candidates.append(int(station_id))
    candidates.append(station_id)
    return candidates


def _query_geojson(sql: str, resource: str) -> Any:
    try:
        with engine.connect() as connection:
            value = connection.execute(text(sql)).scalar_one_or_none()
    except SQLAlchemyError as exc:
        raise _database_function_error(resource) from exc

    if value is None:
        raise HTTPException(status_code=404, detail=f"No se encontraron datos para {resource}.")

    return jsonable_encoder(parse_json_value(value))


def _execute_station_radius_query(
    sql: str,
    station_id: str,
    radius: int,
    resource: str,
    scalar: bool = False,
) -> Any:
    last_error: SQLAlchemyError | None = None

    for candidate in _station_id_candidates(station_id):
        try:
            with engine.connect() as connection:
                result = connection.execute(
                    text(sql),
                    {"station_id": candidate, "radius": radius},
                )
                return result.scalar_one_or_none() if scalar else result.mappings().first()
        except SQLAlchemyError as exc:
            last_error = exc

    raise _database_function_error(resource) from last_error


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "API del proyecto de metro y homicidios funcionando.",
        "docs": "/docs",
    }


@app.get("/health")
def health() -> dict[str, str]:
    try:
        test_connection()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="La API esta activa, pero no pudo conectarse a PostgreSQL.",
        ) from exc

    return {"status": "ok", "database": "connected"}


@app.get("/stations")
def get_stations() -> Any:
    return _query_geojson("SELECT api.estaciones_geojson();", "las estaciones")


@app.get("/homicides")
def get_homicides() -> Any:
    return _query_geojson("SELECT api.homicidios_geojson();", "los homicidios")


@app.get("/stations/search", response_model=list[StationSearchResult])
def search_stations(
    q: str = Query(..., min_length=1, description="Texto para buscar estaciones"),
    limit: int = Query(20, ge=1, le=50, description="Cantidad maxima de estaciones"),
) -> list[dict[str, Any]]:
    query_text = q.strip()
    if not query_text:
        raise HTTPException(status_code=422, detail="El parametro q no puede estar vacio.")

    try:
        with engine.connect() as connection:
            rows = connection.execute(
                text("SELECT * FROM api.buscar_estaciones(:q, :limit);"),
                {"q": query_text, "limit": limit},
            ).mappings()
            stations = [row_to_dict(row) for row in rows]
    except SQLAlchemyError as exc:
        raise _database_function_error("la busqueda de estaciones") from exc

    return [
        {
            "station_id": _first_value(station, "station_id", "id", "gid"),
            "station_name": _first_value(station, "station_name", "name", "nombre", "estacion"),
            "borough": _first_value(station, "borough", "boro", "district", "distrito"),
            "routes": _first_value(station, "routes", "route", "rutas"),
            "longitude": _first_value(station, "longitude", "lon", "lng", "x"),
            "latitude": _first_value(station, "latitude", "lat", "y"),
        }
        for station in stations
    ]


@app.get("/stations/{station_id}/homicides/count", response_model=HomicideCountResponse)
def count_homicides_near_station(
    station_id: str,
    radius: int = Query(500, gt=0, le=5000, description="Radio de consulta en metros"),
) -> dict[str, Any]:
    row = _execute_station_radius_query(
        "SELECT * FROM api.contar_homicidios_estacion(:station_id, :radius);",
        station_id,
        radius,
        "el conteo de homicidios",
    )

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontro la estacion o la funcion no retorno resultados.",
        )

    data = row_to_dict(row)
    total = _first_value(data, "total_homicidios", "total", "count", "conteo")
    if total is None:
        raise HTTPException(
            status_code=500,
            detail="La funcion SQL respondio, pero no incluyo el total de homicidios.",
        )

    return {
        "station_id": _first_value(data, "station_id", "id", default=station_id),
        "station_name": _first_value(data, "station_name", "name", "nombre", "estacion"),
        "radio_metros": int(_first_value(data, "radio_metros", "radius", default=radius)),
        "total_homicidios": int(total),
    }


@app.get("/stations/{station_id}/homicides/nearby")
def get_nearby_homicides(
    station_id: str,
    radius: int = Query(500, gt=0, le=5000, description="Radio de consulta en metros"),
) -> Any:
    value = _execute_station_radius_query(
        "SELECT api.homicidios_cerca_geojson(:station_id, :radius);",
        station_id,
        radius,
        "los homicidios cercanos",
        scalar=True,
    )

    if value is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontro la estacion o no hay datos para la consulta solicitada.",
        )

    return jsonable_encoder(parse_json_value(value))
