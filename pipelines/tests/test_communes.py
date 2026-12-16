import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from pytest import MonkeyPatch

from mairie_pipeline import communes
from mairie_pipeline.communes import normalize_name, parse_communes

FIXTURE = Path(__file__).with_name("fixtures") / "communes.json"


@pytest.fixture
def connection(monkeypatch: MonkeyPatch) -> MagicMock:
    monkeypatch.setenv("PIPELINE_DATABASE_URL", "postgresql+psycopg://localhost/tests")
    engine = MagicMock()
    connection = MagicMock()
    engine.begin.return_value.__enter__.return_value = connection
    monkeypatch.setattr(communes, "create_engine", lambda *args, **kwargs: engine)
    return connection


def archived_parameters(connection: MagicMock) -> dict[str, object]:
    return next(
        dict(call.args[1]) for call in connection.execute.call_args_list
        if "INSERT INTO staging.commune_imports" in str(call.args[0])
    )


def test_archive_preserves_hashed_bytes(connection: MagicMock) -> None:
    assert communes.import_communes(FIXTURE) == 0
    archive = archived_parameters(connection)
    source = FIXTURE.read_bytes()
    assert archive["payload"] == source
    assert archive["sha256"] == hashlib.sha256(source).hexdigest()


@pytest.mark.parametrize("path", [None, FIXTURE])
def test_archive_distinguishes_official_and_local_sources(
    path: Path | None, connection: MagicMock, monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr(communes, "read_source", lambda _: FIXTURE.read_bytes())
    assert communes.import_communes(path) == 0
    archive = archived_parameters(connection)
    extracted_at = archive["extracted_at"]
    if path is None:
        assert archive["source_url"] == communes.SOURCE_URL
        assert isinstance(extracted_at, datetime) and extracted_at.tzinfo is UTC
    else:
        assert archive["source_url"] == "urn:mairietransparente:communes:rejeu-local"
        assert extracted_at is None


def test_preserves_official_identifiers_and_optional_fields() -> None:
    communes = {
        item["code_insee"]: item for item in parse_communes(json.loads(FIXTURE.read_bytes()))
    }
    assert communes["56007"] == {
        "code_insee": "56007",
        "name": "Auray",
        "search_name": "auray",
        "postal_codes": ["56400"],
        "department_code": "56",
        "epci_code": "200043123",
        "population": 14207,
    }
    assert communes["2A004"]["department_code"] == "2A"
    assert communes["2A004"]["postal_codes"] == ["20000", "20090", "20167"]
    assert communes["98412"]["epci_code"] is None
    assert communes["98412"]["postal_codes"] == []
    assert normalize_name("L’Île-d’Yeu") == "l'ile-d'yeu"


@pytest.mark.parametrize("payload", [
    {},
    [],
    [{"code": 56007}],
    [{"code": "56007", "nom": "Auray", "codesPostaux": [56400], "codeDepartement": "56"}],
])
def test_rejects_malformed_source(payload: object) -> None:
    with pytest.raises(ValueError):
        parse_communes(payload)


def test_rejects_duplicate_insee_codes() -> None:
    source = json.loads(FIXTURE.read_bytes())
    with pytest.raises(ValueError, match="dupliqué"):
        parse_communes([*source, source[0]])
