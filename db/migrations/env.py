import os
from pathlib import Path

from alembic import context
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine
from sqlalchemy.exc import ArgumentError, OperationalError
from sqlalchemy.pool import NullPool

config = context.config
expected = (Path(__file__).resolve().parents[1] / "schema-version").read_text().strip()

if ScriptDirectory.from_config(config).get_heads() != [expected]:
    raise SystemExit("La révision db/schema-version doit désigner l’unique tête Alembic.")

if context.is_offline_mode():
    raise SystemExit("Les migrations nécessitent une connexion à PostgreSQL.")

try:
    engine = create_engine(
        os.environ["MIGRATION_DATABASE_URL"], poolclass=NullPool, hide_parameters=True,
    )
    with engine.connect() as connection:
        context.configure(connection=connection, version_table_schema="public")
        with context.begin_transaction():
            context.run_migrations()
except (KeyError, ArgumentError, OperationalError):
    raise SystemExit("Impossible de connecter le rôle de migration à PostgreSQL.") from None
