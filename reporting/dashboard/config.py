"""Configuration for the Phase F reporting dashboard.

Credentials are read from the repository-root .env (git-ignored) and never
exposed to the browser. Only the Flask backend talks to PostgreSQL.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"


@dataclass(frozen=True)
class Settings:
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = ""
    db_user: str = ""
    db_password: str = ""
    connect_timeout: int = 5
    statement_timeout_ms: int = 10000

    @property
    def conninfo(self) -> dict[str, object]:
        return {
            "host": self.db_host,
            "port": self.db_port,
            "dbname": self.db_name,
            "user": self.db_user,
            "password": self.db_password,
            "connect_timeout": self.connect_timeout,
            "options": f"-c statement_timeout={self.statement_timeout_ms}",
        }

    @classmethod
    def from_env(cls, env_path: Path | None = None) -> "Settings":
        load_dotenv(env_path or ENV_PATH, override=False)
        db_name = os.getenv("POSTGRES_DB", "")
        db_user = os.getenv("POSTGRES_USER", "")
        db_password = os.getenv("POSTGRES_PASSWORD", "")
        missing = [
            key
            for key, value in (
                ("POSTGRES_DB", db_name),
                ("POSTGRES_USER", db_user),
                ("POSTGRES_PASSWORD", db_password),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(
                "Missing database credentials in .env: " + ", ".join(missing)
            )
        return cls(
            db_host=os.getenv("POSTGRES_HOST", "localhost"),
            db_port=int(os.getenv("POSTGRES_PORT", "5432")),
            db_name=db_name,
            db_user=db_user,
            db_password=db_password,
        )
