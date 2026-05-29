from __future__ import annotations

import json
import os
from decimal import Decimal
from typing import Any, Mapping

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


DEFAULT_DATABASE_URL = (
    "postgresql+psycopg://postgres:123456@localhost:5432/proyecto9_metro_homicidios"
)

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)

engine: Engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True,
)


def test_connection() -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def parse_json_value(value: Any) -> Any:
    if value is None or isinstance(value, (dict, list)):
        return value

    if isinstance(value, memoryview):
        value = value.tobytes()

    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")

    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    return value


def _normalize_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)

    if isinstance(value, Mapping):
        return {key: _normalize_value(item) for key, item in value.items()}

    if isinstance(value, list):
        return [_normalize_value(item) for item in value]

    return parse_json_value(value)


def row_to_dict(row: Mapping[str, Any]) -> dict[str, Any]:
    return {key: _normalize_value(value) for key, value in dict(row).items()}
