from pathlib import Path

import pytest
from pytest import CaptureFixture, MonkeyPatch

from mairie_pipeline import cli
from mairie_pipeline.schema import SchemaError


def test_help_does_not_require_database(
    monkeypatch: MonkeyPatch, capsys: CaptureFixture[str],
) -> None:
    def unexpected_connection() -> None:
        pytest.fail("L’aide ne doit pas contacter la base.")

    monkeypatch.setattr(cli, "require_schema", unexpected_connection)
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--help"])

    assert exit_info.value.code == 0
    assert "{extract,normalize,match,enrich,publish}" in capsys.readouterr().out


@pytest.mark.parametrize("step", ["extract", "normalize", "match", "enrich", "publish"])
def test_every_step_requires_compatible_schema(
    step: str, monkeypatch: MonkeyPatch, capsys: CaptureFixture[str],
) -> None:
    def reject() -> None:
        raise SchemaError("Révision de schéma incompatible.")

    monkeypatch.setattr(cli, "require_schema", reject)
    assert cli.main([step]) == 1
    assert capsys.readouterr().err == "Révision de schéma incompatible.\n"


def test_commune_import_dispatches_after_schema_check(monkeypatch: MonkeyPatch) -> None:
    calls: list[str | Path | None] = []

    def require_schema() -> None:
        calls.append("schéma")

    def import_communes(path: Path | None) -> int:
        calls.append(path)
        return 0

    monkeypatch.setattr(cli, "require_schema", require_schema)
    monkeypatch.setattr(cli, "import_communes", import_communes)
    assert cli.main(["extract", "communes", "--input", "fixture.json"]) == 0
    assert calls == ["schéma", Path("fixture.json")]
