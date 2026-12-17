from pathlib import Path
from uuid import UUID

import pytest
from pytest import CaptureFixture, MonkeyPatch
from sqlalchemy import Engine

from mairie_pipeline import cli, majic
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


def test_commune_import_rejects_rne_source_file(
    monkeypatch: MonkeyPatch, capsys: CaptureFixture[str],
) -> None:
    def unexpected_import(path: Path | None) -> int:
        pytest.fail("L’option RNE ne doit pas déclencher l’import communal.")

    monkeypatch.setattr(cli, "require_schema", lambda: None)
    monkeypatch.setattr(cli, "import_communes", unexpected_import)
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["extract", "--source-file", "rne.csv", "communes"])

    assert exit_info.value.code == 2
    assert "--source-file est réservé à l’extraction du RNE." in capsys.readouterr().err


def test_dirigeants_extract_rejects_rne_source_file(
    monkeypatch: MonkeyPatch, capsys: CaptureFixture[str],
) -> None:
    monkeypatch.setattr(cli, "require_schema", lambda: None)
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["extract", "--source-file", "rne.csv", "dirigeants"])

    assert exit_info.value.code == 2
    assert "--source-file est réservé à l’extraction du RNE." in capsys.readouterr().err


def test_enrich_dispatches_fixture_and_prints_run_id(
    monkeypatch: MonkeyPatch, capsys: CaptureFixture[str],
) -> None:
    run_id = UUID(int=1)
    engine = object()
    paths = (Path("parcelles.csv"), Path("locaux.csv"))
    snapshot = majic.Snapshot((), (), majic.FIXTURE_KEY, ("fixture://p", "fixture://l"))

    def load(archives: tuple[Path, Path] | None, fixture: tuple[Path, Path] | None) -> (
        majic.Snapshot
    ):
        assert archives is None
        assert fixture == paths
        return snapshot

    def enrich(target: Engine, source: majic.Snapshot) -> UUID:
        assert target is engine
        assert source is snapshot
        return run_id

    monkeypatch.setattr(cli, "require_schema", lambda: None)
    monkeypatch.setattr(cli, "database", lambda: engine)
    monkeypatch.setattr(majic, "load_snapshot", load)
    monkeypatch.setattr(majic, "enrich", enrich)
    assert cli.main(["enrich", "--fixture", *map(str, paths)]) == 0
    assert f'"pipeline_run_id": "{run_id}"' in capsys.readouterr().out
