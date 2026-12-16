import json
from pathlib import Path

import pytest

from mairie_pipeline.communes import normalize_name, parse_communes

FIXTURE = Path(__file__).with_name("fixtures") / "communes.json"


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
