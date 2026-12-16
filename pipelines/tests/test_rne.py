import json
import os
from datetime import date
from pathlib import Path
from uuid import UUID

import pytest
from pytest import CaptureFixture, MonkeyPatch
from sqlalchemy import Engine, text

from mairie_pipeline import cli, rne
from mairie_pipeline.schema import database

CSV = Path(__file__).with_name("rne-auray.csv")


def test_filter_and_normalize() -> None:
    rows = rne.pilot_rows(CSV.read_bytes())
    assert len(rows) == 4
    assert {row[rne.COMMUNE] for row in rows} == {"56007"}
    first, duplicate, homonym, partial = map(rne.normalize_row, rows)
    assert first == duplicate
    assert first.last_name_normalized == homonym.last_name_normalized == "fictif"
    assert first.first_name_normalized == homonym.first_name_normalized == "eleonore-anne"
    assert first.birth_year == homonym.birth_year == 1980
    assert (first.birth_month, homonym.birth_month) == (2, 3)
    assert first.identity_key != homonym.identity_key
    assert [mandate.kind for mandate in first.mandates] == ["councillor", "function"]
    assert [mandate.kind for mandate in partial.mandates] == ["councillor"]
    assert partial.birth_year is partial.birth_month is None
    assert rne.rne_date("17/02/1980") == date(1980, 2, 17)


def test_invalid_input() -> None:
    data = CSV.read_bytes()
    with pytest.raises(rne.RneError, match="Colonnes du CSV RNE incompatibles"):
        rne.pilot_rows(b"autre;csv\n")
    with pytest.raises(rne.RneError, match="Aucune ligne RNE pour Auray"):
        rne.pilot_rows(data.replace(b"56007", b"56001"))
    row = rne.pilot_rows(data)[0]
    with pytest.raises(rne.RneError, match="Date invalide"):
        rne.normalize_row({**row, rne.MANDATE_START: "2020-02-31"})


@pytest.fixture
def rne_database(monkeypatch: MonkeyPatch) -> Engine:
    url = os.environ.get("RNE_TEST_DATABASE_URL")
    if url is None:
        pytest.skip("Configurer RNE_TEST_DATABASE_URL sur une base de test dédiée et migrée.")
    monkeypatch.setenv("PIPELINE_DATABASE_URL", url)
    return database()


def snapshot(engine: Engine, run_id: UUID) -> tuple[object, ...]:
    with engine.connect() as connection:
        return tuple(connection.execute(text("""
            SELECT jsonb_array_length(s.raw_rows), s.source_extracted_at, r.status, r.finished_at,
                   (SELECT count(*) FROM core.elected_official WHERE pipeline_run_id = r.id),
                   (SELECT count(*) FROM core.elected_mandate m
                    JOIN core.elected_official o ON o.id = m.official_id
                    WHERE o.pipeline_run_id = r.id),
                   (SELECT count(*) FROM public.elected_officials WHERE pipeline_run_id = r.id),
                   (SELECT count(*) FROM public.elected_mandates WHERE pipeline_run_id = r.id)
            FROM staging.rne_snapshot s JOIN ops.pipeline_runs r ON r.id = s.pipeline_run_id
            WHERE r.id = :run_id
        """), {"run_id": run_id}).one())


@pytest.mark.parametrize(("function", "function_start"), [("Maire", ""), ("", "2020-05-20")])
def test_publish_councillor_with_incomplete_function(
    rne_database: Engine, capsys: CaptureFixture[str], tmp_path: Path,
    function: str, function_start: str,
) -> None:
    header, row, *_ = CSV.read_text().splitlines()
    source = tmp_path / "incomplete.csv"
    source.write_text(f"{header}\n{row.rsplit(';', 2)[0]};{function};{function_start}\n")

    assert cli.main(["extract", "--source-file", str(source)]) == 0
    run_id = UUID(json.loads(capsys.readouterr().out)["pipeline_run_id"])
    assert cli.main(["normalize", "--run-id", str(run_id)]) == 0
    assert cli.main(["publish", "--run-id", str(run_id)]) == 0
    assert snapshot(rne_database, run_id)[4:] == (1, 1, 1, 1)
    with rne_database.connect() as connection:
        assert connection.execute(text("""
            SELECT kind, started_on FROM public.elected_mandates WHERE pipeline_run_id = :run_id
        """), {"run_id": run_id}).one() == ("councillor", date(2020, 5, 18))


def test_extract_normalize_publish_replay(
    rne_database: Engine, capsys: CaptureFixture[str], tmp_path: Path,
) -> None:
    def step(*args: str) -> UUID:
        assert cli.main(list(args)) == 0
        return UUID(json.loads(capsys.readouterr().out)["pipeline_run_id"])

    run_id = step("extract", "--source-file", str(CSV))
    assert step("normalize", "--run-id", str(run_id)) == run_id
    assert step("publish", "--run-id", str(run_id)) == run_id
    first = snapshot(rne_database, run_id)
    assert first[0] == 4
    assert first[1] is not None and first[2] == "succeeded" and first[3] is not None
    assert first[4:] == (3, 4, 3, 4)

    assert step("extract", "--source-file", str(CSV)) == run_id
    assert step("normalize", "--run-id", str(run_id)) == run_id
    assert step("publish", "--run-id", str(run_id)) == run_id
    assert snapshot(rne_database, run_id) == first

    invalid = tmp_path / "invalid.csv"
    invalid.write_bytes(CSV.read_bytes().replace(b"2020-05-18", b"2020-02-31"))
    invalid_id = step("extract", "--source-file", str(invalid))
    assert cli.main(["normalize", "--run-id", str(invalid_id)]) == 1
    assert capsys.readouterr().err == "Date invalide dans une ligne RNE d’Auray.\n"
    assert cli.main(["publish", "--run-id", str(invalid_id)]) == 1
    assert "Run RNE non normalisé" in capsys.readouterr().err
    assert snapshot(rne_database, invalid_id)[2::2] == ("failed", 0, 0)
    assert snapshot(rne_database, run_id) == first

    lineage = {"pipeline_run_id", "source_key", "source_extracted_at"}
    with rne_database.connect() as connection:
        officials = connection.execute(text("SELECT * FROM public.elected_officials"))
        assert set(officials.keys()) == lineage | {"id", "code_insee", "last_name", "first_name"}
        mandates = connection.execute(text("SELECT * FROM public.elected_mandates"))
        assert set(mandates.keys()) == lineage | {
            "id", "official_id", "code_insee", "kind", "label", "started_on",
        }
        for row in [*officials.mappings(), *mandates.mappings()]:
            assert row["pipeline_run_id"] == run_id
            assert row["source_extracted_at"] == first[1]
            assert row["source_key"] == rne.SOURCE_KEY
