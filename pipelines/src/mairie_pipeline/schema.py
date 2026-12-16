import os
from pathlib import Path

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

VERSION_FILE = Path(__file__).resolve().parents[3] / "db" / "schema-version"


class SchemaError(Exception):
    """Révision de base inutilisable."""


def database() -> Engine:
    return create_engine(
        os.environ["PIPELINE_DATABASE_URL"],
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )


def require_schema() -> None:
    try:
        expected = VERSION_FILE.read_text().strip()
        engine = database()
        with engine.connect() as connection:
            versions: list[str] = list(
                connection.execute(text("SELECT version_num FROM public.alembic_version")).scalars()
            )
    except (KeyError, OSError, SQLAlchemyError, ValueError):
        raise SchemaError("Révision de schéma indisponible.") from None

    if not expected or versions != [expected]:
        raise SchemaError("Révision de schéma incompatible avec le pipeline.")
