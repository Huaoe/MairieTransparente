import json
import os
from pathlib import Path
from uuid import UUID

import pytest
from pytest import CaptureFixture, MonkeyPatch
from sqlalchemy import Engine, text

from mairie_pipeline import cli, majic, officers
from mairie_pipeline.schema import database

FIXTURES = Path(__file__).with_name("fixtures")
PARCELS = FIXTURES / "majic-parcelles-56.csv"
LOCALS = FIXTURES / "majic-locaux-56.csv"
RNE = Path(__file__).with_name("rne-auray.csv")


def test_matches_exact_siren_and_filters_auray_with_real_csv_layout() -> None:
    snapshot = majic.load_snapshot(fixture=(PARCELS, LOCALS))
    assert snapshot.source_key == majic.FIXTURE_KEY
    assert len(snapshot.parcels) == 6
    assert len(snapshot.locals) == 3
    parcels, rights = majic._linked_properties(snapshot, {"560070001", "560070002"})
    assert {right.siren for right in rights} == {"560070001", "560070002"}
    assert len(rights) == 6
    assert {idu: parcel.surface_m2 for idu, parcel in parcels.items()} == {
        "56007000AB0001": 1200, "56007000AB0002": 500, "56007000AB0006": None,
    }
    assert parcels["56007000AB0001"].land_uses == {"Terres", "Jardins"}
    assert set(rights.values()) == {"0012 RUE DU TÉMOIN", None}


def test_rejects_incorrect_schema_conflicting_area_and_unverified_archives(tmp_path: Path) -> None:
    bad = tmp_path / "bad.csv"
    bad.write_text("SIREN;surface\n560070001;123\n", encoding="utf-8")
    with pytest.raises(majic.MajicError, match="En-tête DGFiP inattendu"):
        majic.load_snapshot(fixture=(bad, LOCALS))
    with pytest.raises(majic.MajicError, match="Archive différente"):
        majic.load_snapshot(archives=(bad, bad))
    header, first, *_ = PARCELS.read_text(encoding="utf-8").splitlines()
    bad.write_text(f"{header}\n{first}\n{first.replace(';1200;', ';1400;')}\n", encoding="utf-8")
    snapshot = majic.load_snapshot(fixture=(bad, LOCALS))
    with pytest.raises(majic.MajicError, match="Contenances cadastrales contradictoires"):
        majic._linked_properties(snapshot, {"560070001"})


@pytest.fixture
def majic_database(monkeypatch: MonkeyPatch) -> Engine:
    url = os.getenv("RNE_TEST_DATABASE_URL")
    if url is None:
        pytest.skip("Configurer RNE_TEST_DATABASE_URL sur une base de test dédiée et migrée.")
    monkeypatch.setenv("PIPELINE_DATABASE_URL", url)
    return database()


def test_enrich_publish_replay_and_hide_runs_when_upstream_changes(
    majic_database: Engine, tmp_path: Path, capsys: CaptureFixture[str],
) -> None:
    def command(*args: str) -> UUID:
        assert cli.main(list(args)) == 0
        return UUID(str(json.loads(capsys.readouterr().out)["pipeline_run_id"]))

    def summary() -> dict[str, object]:
        with majic_database.connect() as db:
            return dict(db.execute(text("""
                SELECT * FROM public.commune_summary WHERE code_insee = '56007'
            """)).mappings().one())

    command("extract", "communes", "--input", str(FIXTURES / "communes.json"))
    rne_id = command("extract", "--source-file", str(RNE))
    command("normalize", "--run-id", str(rne_id))
    command("publish", "--run-id", str(rne_id))

    source = json.loads(officers.DEFAULT_FIXTURE_PATH.read_text(encoding="utf-8"))
    candidate = source["candidates"][0]
    source["candidates"].append({**candidate, "birth_month": 3})
    source["source_key"] = "fixture_inpi_majic_test"
    custom = tmp_path / "officers.json"
    custom.write_text(json.dumps(source), encoding="utf-8")
    officer_id = command("extract", "dirigeants", "--input", str(custom))
    match_id = command("match", "--run-id", str(officer_id))
    assert cli.main(["enrich", "--fixture", str(PARCELS), str(LOCALS)]) == 1
    assert "Aucun rapprochement publié actif" in capsys.readouterr().err
    assert summary()["inpi"] is None
    command("publish", "--run-id", str(match_id))

    majic_id = command("enrich", "--fixture", str(PARCELS), str(LOCALS))
    header, *rows = PARCELS.read_text(encoding="utf-8").splitlines()
    reordered = tmp_path / "reordered.csv"
    reordered.write_text("\n".join([header, *reversed(rows)]) + "\n", encoding="utf-8")
    assert command("enrich", "--fixture", str(reordered), str(LOCALS)) == majic_id
    before = summary()
    assert before["deduplicated_surface_m2"] is None and before["dgfip"] is None
    with majic_database.connect() as db:
        assert db.execute(text("SELECT count(*) FROM public.property_rights")).scalar_one() == 0
    command("publish", "--run-id", str(majic_id))

    after = summary()
    assert after["officials_with_private_mandate"] == 2
    assert after["linked_companies_count"] == 2
    assert after["deduplicated_surface_m2"] == 1700
    assert isinstance(dgfip := after["dgfip"], dict)
    assert dgfip["pipeline_run_id"] == str(majic_id)
    assert dgfip["source_key"] == majic.FIXTURE_KEY
    assert dgfip["source_date"] == "2026-01-01"
    with majic_database.connect() as db:
        public = db.execute(text("SELECT * FROM public.property_rights"))
        assert not {"N° Majic", "raw_rows", "birth_month", "denomination"} & set(public.keys())
        rights = public.mappings().all()
        assert len(rights) == 6
        assert {r["siren"] for r in rights} == {"560070001", "560070002"}
        assert {r["match_run_id"] for r in rights} == {match_id}
        assert {r["property_nature"] for r in rights} == {"local", "parcelle"}
        assert {r["surface_m2"] for r in rights if r["property_nature"] == "local"} == {None}
        assert {r["surface_m2"] for r in rights if r["property_nature"] == "parcelle"} == {
            500, 1200,
        }
        assert db.execute(text("""
            SELECT count(DISTINCT l.official_id) FROM public.property_rights AS r
            JOIN public.official_company_links AS l
              ON l.pipeline_run_id = r.match_run_id AND l.siren = r.siren
            WHERE r.idu = '56007000AB0001'
        """)).scalar_one() == 2
        assert db.execute(text("SELECT count(*) FROM public.majic_parcels")).scalar_one() == 3
        assert db.execute(text("""
            SELECT bool_and(NOT has_schema_privilege('mairie_web', s, 'USAGE'))
            FROM unnest(ARRAY['staging', 'core', 'ops']) AS s
        """)).scalar_one() is True

    changed = tmp_path / "changed.csv"
    changed.write_text(
        PARCELS.read_text(encoding="utf-8").replace(";1200;", ";1400;"), encoding="utf-8",
    )
    changed_id = command("enrich", "--fixture", str(changed), str(LOCALS))
    assert changed_id != majic_id
    assert summary()["deduplicated_surface_m2"] == 1700
    command("publish", "--run-id", str(changed_id))
    assert summary()["deduplicated_surface_m2"] == 1900

    source["candidates"] = []
    custom.write_text(json.dumps(source), encoding="utf-8")
    empty_officer_id = command("extract", "dirigeants", "--input", str(custom))
    empty_match_id = command("match", "--run-id", str(empty_officer_id))
    command("publish", "--run-id", str(empty_match_id))
    assert summary()["deduplicated_surface_m2"] is None
    assert cli.main(["publish", "--run-id", str(majic_id)]) == 1
    assert "ne cible pas le rapprochement publié actif" in capsys.readouterr().err
    empty_id = command("enrich", "--fixture", str(PARCELS), str(LOCALS))
    command("publish", "--run-id", str(empty_id))
    empty = summary()
    assert empty["deduplicated_surface_m2"] == 0
    assert empty["officials_with_private_mandate"] == 0
    assert empty["linked_companies_count"] == 0
    assert empty["dgfip"] is not None and empty["inpi"] is not None

    replacement_rne = tmp_path / "rne.csv"
    replacement_rne.write_bytes(RNE.read_bytes() + b"\n")
    new_rne_id = command("extract", "--source-file", str(replacement_rne))
    command("normalize", "--run-id", str(new_rne_id))
    command("publish", "--run-id", str(new_rne_id))
    assert summary()["deduplicated_surface_m2"] is None
    assert summary()["inpi"] is None
