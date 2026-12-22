"""Read-only PostgreSQL access for the dashboard backend."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import psycopg
from psycopg.rows import dict_row

from .config import Settings


class DatabaseUnavailable(Exception):
    """Raised when PostgreSQL cannot be reached or a query fails."""


def to_json_value(value: Any) -> Any:
    """Convert psycopg values into JSON-safe Python primitives."""
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: to_json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_json_value(item) for item in value]
    return str(value)


@contextmanager
def connection(settings: Settings) -> Iterator[psycopg.Connection]:
    try:
        with psycopg.connect(
            **settings.conninfo,
            row_factory=dict_row,
            autocommit=True,
        ) as conn:
            yield conn
    except psycopg.Error as exc:
        raise DatabaseUnavailable("Database unavailable") from exc


def fetch_all(
    settings: Settings, sql: str, params: Sequence[Any] = ()
) -> list[dict[str, Any]]:
    """Run a SELECT statement and return JSON-safe row dicts."""
    with connection(settings) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
    return [to_json_value(dict(row)) for row in rows]


def fetch_one(settings: Settings, sql: str) -> dict[str, Any] | None:
    rows = fetch_all(settings, sql)
    return rows[0] if rows else None
