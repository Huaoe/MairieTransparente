from pathlib import Path
from unittest.mock import MagicMock

import pytest
from pytest import MonkeyPatch
from sqlalchemy.exc import OperationalError

from mairie_pipeline import schema


@pytest.fixture
def engine(tmp_path: Path, monkeypatch: MonkeyPatch) -> MagicMock:
    version = tmp_path / "schema-version"
    version.write_text("0001_socle\n")
    monkeypatch.setattr(schema, "VERSION_FILE", version)
    monkeypatch.setenv("PIPELINE_DATABASE_URL", "postgresql+psycopg://localhost/tests")
    engine = MagicMock()
    monkeypatch.setattr(schema, "create_engine", lambda *args, **kwargs: engine)
    return engine


@pytest.mark.parametrize("versions", [[], ["0000"], ["0001_socle", "0002"]])
def test_rejects_missing_wrong_or_multiple_revisions(
    engine: MagicMock, versions: list[str],
) -> None:
    engine.connect.return_value.__enter__.return_value.execute.return_value.scalars.return_value = (
        versions
    )
    with pytest.raises(schema.SchemaError, match="incompatible"):
        schema.require_schema()


def test_accepts_exactly_expected_revision(engine: MagicMock) -> None:
    connection = engine.connect.return_value.__enter__.return_value
    connection.execute.return_value.scalars.return_value = ["0001_socle"]
    schema.require_schema()
    assert str(connection.execute.call_args.args[0]) == (
        "SELECT version_num FROM public.alembic_version"
    )


def test_connection_error_does_not_expose_details(engine: MagicMock) -> None:
    engine.connect.side_effect = OperationalError(None, None, Exception("info interne"))
    with pytest.raises(schema.SchemaError, match="^Révision de schéma indisponible\\.$"):
        schema.require_schema()
