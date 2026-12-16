import json
import os
from datetime import date
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from pytest import CaptureFixture, MonkeyPatch
from sqlalchemy import Engine, text

from mairie_pipeline import cli, matching, officers
from mairie_pipeline.schema import database

RNE_CSV = Path(__file__).with_name("rne-auray.csv")


def test_default_fixture_extract_and_strict_matching() -> None:
    source = officers.JsonFileOfficerSource()
    extracted = source.extract("56007")
    assert extracted.code_insee == "56007"
    assert extracted.source_key == officers.DEFAULT_SOURCE_KEY
    assert len(extracted.source_sha256) == 64
    assert len(extracted.raw_rows) == 9

    official_feb = matching.OfficialIdentity(
        id=uuid4(),
        last_name_normalized="fictif",
        first_name_normalized="eleonore-anne",
        birth_month=2,
        birth_year=1980,
    )
    official_mar = matching.OfficialIdentity(
        id=uuid4(),
        last_name_normalized="fictif",
        first_name_normalized="eleonore-anne",
        birth_month=3,
        birth_year=1980,
    )
    official_no_birth = matching.OfficialIdentity(
        id=uuid4(),
        last_name_normalized="exemple",
        first_name_normalized="camille",
        birth_month=None,
        birth_year=None,
    )

    accepted, audited = matching.evaluate_candidates(
        extracted.raw_rows, [official_feb, official_mar, official_no_birth],
    )

    assert [(link.official_id, link.candidate.siren) for link in accepted] == [
        (official_feb.id, "560070001"),
        (official_feb.id, "560070002"),
    ]
    assert accepted[0].candidate.started_on == date(2021, 3, 15)
    assert accepted[1].candidate.company_status == "ceased"

    reasons_by_siren = {item.siren: item.rejection_reason for item in audited}
    assert reasons_by_siren == {
        "560070003": "birth_month_mismatch",
        "560070004": "missing_birth_month",
        "560070005": "missing_birth_year",
        "560070006": "missing_birth_date",
        "560070007": "official_missing_birth_date",
    }


def test_edge_cases_year_only_mismatch_ambiguity_and_invalid() -> None:
    official_1 = matching.OfficialIdentity(uuid4(), "dupont", "alice", 4, 1975)
    official_2 = matching.OfficialIdentity(uuid4(), "dupont", "alice", 4, 1975)
    official_3 = matching.OfficialIdentity(uuid4(), "moreau", "paul", 6, 1982)

    rows: list[dict[str, object]] = [
        {
            "siren": "123456789",
            "denomination": "SCI AMBIGUE",
            "role": "Gérant",
            "last_name": "Dupont",
            "first_name": "Alice",
            "birth_month": 4,
            "birth_year": 1975,
        },
        {
            "siren": "123456780",
            "denomination": "SCI ANNEE SEULE",
            "role": "Gérant",
            "last_name": "Moreau",
            "first_name": "Paul",
            "date_de_naissance": "1982",
        },
        {
            "siren": "123456781",
            "denomination": "SCI ANNEE DIFFERENTE",
            "role": "Gérant",
            "last_name": "Moreau",
            "first_name": "Paul",
            "birth_month": 6,
            "birth_year": 1983,
        },
        {
            "siren": "123456782",
            "denomination": "SCI MOIS ET ANNEE DIFFERENTS",
            "role": "Gérant",
            "last_name": "Moreau",
            "first_name": "Paul",
            "birth_month": 11,
            "birth_year": 1985,
        },
        {
            "siren": "BAD_SIREN",
            "denomination": "SCI INVALIDE",
            "role": "Gérant",
            "last_name": "Moreau",
            "first_name": "Paul",
            "birth_month": 6,
            "birth_year": 1982,
        },
        {
            "siren": "123456783",
            "denomination": "SCI MOIS 13",
            "role": "Gérant",
            "last_name": "Moreau",
            "first_name": "Paul",
            "birth_month": 13,
            "birth_year": 1982,
        },
        {
            "siren": "123456784",
            "denomination": "SCI JOUR INVALIDE",
            "role": "Gérant",
            "last_name": "Moreau",
            "first_name": "Paul",
            "date_de_naissance": "1982-02-31",
        },
    ]

    accepted, audited = matching.evaluate_candidates(rows, [official_1, official_2, official_3])
    assert accepted == []
    assert [(item.siren, item.rejection_reason) for item in audited] == [
        ("123456789", "ambiguous_official_identity"),
        ("123456780", "missing_birth_month"),
        ("123456781", "birth_year_mismatch"),
        ("123456782", "birth_date_mismatch"),
        ("BAD_SIREN", "invalid_candidate"),
        ("123456783", "invalid_candidate"),
        ("123456784", "invalid_candidate"),
    ]


def test_json_source_rejects_invalid_inputs(tmp_path: Path) -> None:
    missing = officers.JsonFileOfficerSource(tmp_path / "absent.json")
    with pytest.raises(officers.OfficerSourceError, match="Impossible de lire"):
        missing.extract("56007")

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not json")
    with pytest.raises(officers.OfficerSourceError, match="illisible"):
        officers.JsonFileOfficerSource(bad_json).extract("56007")

    wrong_commune = tmp_path / "wrong.json"
    wrong_commune.write_text(json.dumps({"code_insee": "56001", "candidates": []}))
    with pytest.raises(officers.OfficerSourceError, match="56007"):
        officers.JsonFileOfficerSource(wrong_commune).extract("56007")


@pytest.fixture
def match_database(monkeypatch: MonkeyPatch) -> Engine:
    url = os.environ.get("RNE_TEST_DATABASE_URL")
    if url is None:
        pytest.skip("Configurer RNE_TEST_DATABASE_URL sur une base de test dédiée et migrée.")
    monkeypatch.setenv("PIPELINE_DATABASE_URL", url)
    return database()


def test_extract_match_publish_replay_and_audit_isolation(
    match_database: Engine, capsys: CaptureFixture[str],
) -> None:
    def run_json(*args: str) -> dict[str, object]:
        assert cli.main(list(args)) == 0
        result: dict[str, object] = json.loads(capsys.readouterr().out)
        return result

    rne_run_id = UUID(str(run_json("extract", "--source-file", str(RNE_CSV))["pipeline_run_id"]))
    run_json("normalize", "--run-id", str(rne_run_id))
    run_json("publish", "--run-id", str(rne_run_id))

    officer_run_id = UUID(str(run_json("extract", "dirigeants")["pipeline_run_id"]))
    assert UUID(str(run_json("extract", "dirigeants")["pipeline_run_id"])) == officer_run_id

    match_out = run_json("match", "--run-id", str(officer_run_id))
    match_run_id = UUID(str(match_out["pipeline_run_id"]))
    assert match_out["accepted_links"] == 2
    assert match_out["audited_rejections"] == 5

    replay_out = run_json("match", "--run-id", str(officer_run_id))
    assert UUID(str(replay_out["pipeline_run_id"])) == match_run_id
    assert replay_out["accepted_links"] == 2
    assert replay_out["audited_rejections"] == 5

    assert cli.main(["publish", "--run-id", str(match_run_id)]) == 0
    capsys.readouterr()
    assert cli.main(["publish", "--run-id", str(match_run_id)]) == 0
    capsys.readouterr()

    assert cli.main(["match"]) == 1
    assert "--run-id" in capsys.readouterr().err
    assert cli.main(["match", "--run-id", str(uuid4())]) == 1
    assert "Run dirigeants inconnu" in capsys.readouterr().err

    with match_database.connect() as connection:
        public_res = connection.execute(
            text("SELECT * FROM public.official_company_links ORDER BY siren")
        )
        columns = set(public_res.keys())
        assert columns == {
            "id",
            "code_insee",
            "official_id",
            "siren",
            "company_denomination",
            "company_legal_form",
            "company_naf_code",
            "company_status",
            "role",
            "started_on",
            "matching_rule_version",
            "pipeline_run_id",
            "source_key",
            "source_extracted_at",
        }
        assert not any("birth" in col or "audit" in col or "reject" in col for col in columns)

        public_rows = list(public_res.mappings())
        assert [row["siren"] for row in public_rows] == ["560070001", "560070002"]
        for row in public_rows:
            assert row["code_insee"] == "56007"
            assert row["pipeline_run_id"] == match_run_id
            assert row["matching_rule_version"] == matching.MATCHING_RULE_VERSION
            assert row["source_key"] == officers.DEFAULT_SOURCE_KEY
            assert row["source_extracted_at"] is not None

        audit_rows = list(
            connection.execute(
                text("""
                    SELECT siren, rejection_reason, matching_rule_version
                    FROM core.match_audit
                    WHERE pipeline_run_id = :run_id
                    ORDER BY siren
                """),
                {"run_id": match_run_id},
            ).mappings()
        )
        assert [(row["siren"], row["rejection_reason"]) for row in audit_rows] == [
            ("560070003", "birth_month_mismatch"),
            ("560070004", "missing_birth_month"),
            ("560070005", "missing_birth_year"),
            ("560070006", "missing_birth_date"),
            ("560070007", "official_missing_birth_date"),
        ]
        assert all(
            row["matching_rule_version"] == matching.MATCHING_RULE_VERSION for row in audit_rows
        )


def test_unpublished_match_does_not_overwrite_published_company_details(
    match_database: Engine, capsys: CaptureFixture[str], tmp_path: Path,
) -> None:
    def run_json(*args: str) -> dict[str, object]:
        assert cli.main(list(args)) == 0
        result: dict[str, object] = json.loads(capsys.readouterr().out)
        return result

    rne_run_id = UUID(str(run_json("extract", "--source-file", str(RNE_CSV))["pipeline_run_id"]))
    run_json("normalize", "--run-id", str(rne_run_id))
    run_json("publish", "--run-id", str(rne_run_id))

    off_1 = UUID(str(run_json("extract", "dirigeants")["pipeline_run_id"]))
    match_1 = UUID(str(run_json("match", "--run-id", str(off_1))["pipeline_run_id"]))
    run_json("publish", "--run-id", str(match_1))

    updated_fixture = tmp_path / "updated_officers.json"
    raw = json.loads(officers.DEFAULT_FIXTURE_PATH.read_text(encoding="utf-8"))
    raw["candidates"][0]["denomination"] = "SCI RENOMMEE NON PUBLIEE"
    raw["candidates"][0]["status"] = "ceased"
    updated_fixture.write_text(json.dumps(raw), encoding="utf-8")

    off_2 = UUID(
        str(run_json("extract", "dirigeants", "--input", str(updated_fixture))["pipeline_run_id"])
    )
    match_2 = UUID(str(run_json("match", "--run-id", str(off_2))["pipeline_run_id"]))
    assert match_2 != match_1

    with match_database.connect() as connection:
        row = connection.execute(
            text("""
                SELECT company_denomination, company_status, pipeline_run_id
                FROM public.official_company_links
                WHERE siren = '560070001'
            """)
        ).mappings().one()
        assert row["company_denomination"] == "SCI DU PORT D'AURAY"
        assert row["company_status"] == "active"
        assert row["pipeline_run_id"] == match_1

    run_json("publish", "--run-id", str(match_2))
    with match_database.connect() as connection:
        row = connection.execute(
            text("""
                SELECT company_denomination, company_status, pipeline_run_id
                FROM public.official_company_links
                WHERE siren = '560070001'
            """)
        ).mappings().one()
        assert row["company_denomination"] == "SCI RENOMMEE NON PUBLIEE"
        assert row["company_status"] == "ceased"
        assert row["pipeline_run_id"] == match_2


def test_publish_rejects_match_targeting_inactive_rne_snapshot(
    match_database: Engine, capsys: CaptureFixture[str], tmp_path: Path,
) -> None:
    def run_json(*args: str) -> dict[str, object]:
        assert cli.main(list(args)) == 0
        result: dict[str, object] = json.loads(capsys.readouterr().out)
        return result

    rne_1 = UUID(str(run_json("extract", "--source-file", str(RNE_CSV))["pipeline_run_id"]))
    run_json("normalize", "--run-id", str(rne_1))
    run_json("publish", "--run-id", str(rne_1))

    off_id = UUID(str(run_json("extract", "dirigeants")["pipeline_run_id"]))
    match_1 = UUID(str(run_json("match", "--run-id", str(off_id))["pipeline_run_id"]))
    run_json("publish", "--run-id", str(match_1))

    second_csv = tmp_path / "rne-auray-v2.csv"
    second_csv.write_bytes(RNE_CSV.read_bytes() + b"\n")
    rne_2 = UUID(str(run_json("extract", "--source-file", str(second_csv))["pipeline_run_id"]))
    run_json("normalize", "--run-id", str(rne_2))
    match_2 = UUID(
        str(
            run_json("match", "--run-id", str(off_id), "--rne-run-id", str(rne_2))[
                "pipeline_run_id"
            ]
        )
    )

    assert cli.main(["publish", "--run-id", str(match_2)]) == 1
    assert "pas le run RNE publié actif" in capsys.readouterr().err

    with match_database.connect() as connection:
        visible: int = connection.execute(
            text("SELECT count(*) FROM public.official_company_links WHERE pipeline_run_id = :id"),
            {"id": match_1},
        ).scalar_one()
        assert visible == 2
