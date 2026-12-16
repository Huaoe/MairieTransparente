"""Rapprochement strict élu ↔ dirigeant d’entreprise et audit interne des rejets."""

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Engine, text
from sqlalchemy.engine import Connection

from mairie_pipeline import rne
from mairie_pipeline.officers import (
    OfficerCandidate,
    OfficerSource,
    parse_candidate,
)

MATCHING_RULE_VERSION = "strict-name-first-birth-ym-v1"


class MatchError(Exception):
    """Entrée ou état du rapprochement élu-dirigeant invalide."""


@dataclass(frozen=True)
class OfficialIdentity:
    id: UUID
    last_name_normalized: str
    first_name_normalized: str
    birth_month: int | None
    birth_year: int | None


@dataclass(frozen=True)
class AcceptedLink:
    official_id: UUID
    candidate: OfficerCandidate


@dataclass(frozen=True)
class AuditedRejection:
    candidate_key: str
    siren: str | None
    last_name_normalized: str | None
    first_name_normalized: str | None
    birth_month: int | None
    birth_year: int | None
    matched_name_official_count: int
    rejection_reason: str


@dataclass(frozen=True)
class MatchOutcome:
    pipeline_run_id: UUID
    accepted_links: int
    audited_rejections: int


def _candidate_key(row: Mapping[str, object]) -> str:
    canonical = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def evaluate_candidates(
    raw_rows: Sequence[Mapping[str, object]],
    officials: Sequence[OfficialIdentity],
) -> tuple[list[AcceptedLink], list[AuditedRejection]]:
    """Évalue les candidats selon la règle stricte (nom, prénom, mois, année exacts)."""
    officials_by_name: dict[tuple[str, str], list[OfficialIdentity]] = {}
    for official in officials:
        key = (official.last_name_normalized, official.first_name_normalized)
        officials_by_name.setdefault(key, []).append(official)

    accepted: list[AcceptedLink] = []
    audited: list[AuditedRejection] = []

    for row in raw_rows:
        cand_key = _candidate_key(row)
        try:
            candidate = parse_candidate(row)
        except ValueError:
            raw_siren = row.get("siren")
            safe_siren = raw_siren.strip()[:20] if isinstance(raw_siren, str) else None
            audited.append(
                AuditedRejection(
                    candidate_key=cand_key,
                    siren=safe_siren or None,
                    last_name_normalized=None,
                    first_name_normalized=None,
                    birth_month=None,
                    birth_year=None,
                    matched_name_official_count=0,
                    rejection_reason="invalid_candidate",
                )
            )
            continue

        if candidate.person_type == "legal_entity":
            continue

        last_norm = rne.normalize_name(candidate.last_name)
        first_norm = rne.normalize_name(candidate.first_name)
        if not last_norm or not first_norm:
            audited.append(
                AuditedRejection(
                    candidate_key=cand_key,
                    siren=candidate.siren,
                    last_name_normalized=last_norm or None,
                    first_name_normalized=first_norm or None,
                    birth_month=candidate.birth_month,
                    birth_year=candidate.birth_year,
                    matched_name_official_count=0,
                    rejection_reason="invalid_candidate",
                )
            )
            continue

        name_matches = officials_by_name.get((last_norm, first_norm), [])

        if candidate.birth_month is None or candidate.birth_year is None:
            if candidate.birth_month is None and candidate.birth_year is None:
                missing_reason = "missing_birth_date"
            elif candidate.birth_month is None:
                missing_reason = "missing_birth_month"
            else:
                missing_reason = "missing_birth_year"
            audited.append(
                AuditedRejection(
                    candidate_key=cand_key,
                    siren=candidate.siren,
                    last_name_normalized=last_norm,
                    first_name_normalized=first_norm,
                    birth_month=candidate.birth_month,
                    birth_year=candidate.birth_year,
                    matched_name_official_count=len(name_matches),
                    rejection_reason=missing_reason,
                )
            )
            continue

        if not name_matches:
            continue

        exact_matches = [
            official
            for official in name_matches
            if official.birth_month == candidate.birth_month
            and official.birth_year == candidate.birth_year
        ]
        if len(exact_matches) == 1:
            accepted.append(AcceptedLink(official_id=exact_matches[0].id, candidate=candidate))
            continue

        if len(exact_matches) > 1:
            reason = "ambiguous_official_identity"
        else:
            dated_officials = [
                official
                for official in name_matches
                if official.birth_month is not None and official.birth_year is not None
            ]
            if not dated_officials:
                reason = "official_missing_birth_date"
            elif any(official.birth_year == candidate.birth_year for official in dated_officials):
                reason = "birth_month_mismatch"
            elif any(official.birth_month == candidate.birth_month for official in dated_officials):
                reason = "birth_year_mismatch"
            else:
                reason = "birth_date_mismatch"

        audited.append(
            AuditedRejection(
                candidate_key=cand_key,
                siren=candidate.siren,
                last_name_normalized=last_norm,
                first_name_normalized=first_norm,
                birth_month=candidate.birth_month,
                birth_year=candidate.birth_year,
                matched_name_official_count=len(name_matches),
                rejection_reason=reason,
            )
        )

    return accepted, audited


def extract_officers(
    engine: Engine,
    source: OfficerSource,
    code_insee: str = rne.AURAY,
) -> UUID:
    """Enregistre un instantané brut de candidats dirigeants de façon idempotente."""
    extracted = source.extract(code_insee)
    with engine.begin() as connection:
        connection.execute(
            text("LOCK TABLE staging.company_officer_snapshot IN SHARE ROW EXCLUSIVE MODE")
        )
        previous: UUID | None = connection.execute(
            text("""
                SELECT pipeline_run_id FROM staging.company_officer_snapshot
                WHERE source_key = :source_key
                  AND code_insee = :code_insee
                  AND source_sha256 = :digest
            """),
            {
                "source_key": extracted.source_key,
                "code_insee": extracted.code_insee,
                "digest": extracted.source_sha256,
            },
        ).scalar_one_or_none()
        if previous is not None:
            return previous

        run_id = uuid4()
        connection.execute(
            text("""
                INSERT INTO ops.pipeline_runs (id, status, finished_at)
                VALUES (:run_id, 'succeeded', now())
            """),
            {"run_id": run_id},
        )
        connection.execute(
            text("""
                INSERT INTO staging.company_officer_snapshot
                    (pipeline_run_id, code_insee, source_key, source_url,
                     source_sha256, raw_rows)
                VALUES (:run_id, :code_insee, :source_key, :source_url,
                        :digest, CAST(:raw_rows AS jsonb))
            """),
            {
                "run_id": run_id,
                "code_insee": extracted.code_insee,
                "source_key": extracted.source_key,
                "source_url": extracted.source_url,
                "digest": extracted.source_sha256,
                "raw_rows": json.dumps(list(extracted.raw_rows), ensure_ascii=False),
            },
        )
    return run_id


def _resolve_rne_run(
    connection: Connection,
    code_insee: str,
    rne_run_id: UUID | None,
) -> UUID:
    if rne_run_id is None:
        published: UUID | None = connection.execute(
            text("""
                SELECT pipeline_run_id FROM core.rne_publication
                WHERE code_insee = :code_insee
            """),
            {"code_insee": code_insee},
        ).scalar_one_or_none()
        if published is None:
            raise MatchError(
                "Aucun run RNE publié pour cette commune : publier le RNE d’abord."
            )
        return published

    normalized_at: datetime | None = connection.execute(
        text("""
            SELECT normalized_at FROM staging.rne_snapshot
            WHERE pipeline_run_id = :run_id AND code_insee = :code_insee
        """),
        {"run_id": rne_run_id, "code_insee": code_insee},
    ).scalar_one_or_none()
    if normalized_at is None:
        raise MatchError("Run RNE inconnu ou non normalisé pour cette commune.")
    return rne_run_id


def _load_officials(connection: Connection, rne_run_id: UUID) -> list[OfficialIdentity]:
    rows = connection.execute(
        text("""
            SELECT id, last_name_normalized, first_name_normalized, birth_month, birth_year
            FROM core.elected_official
            WHERE pipeline_run_id = :rne_run_id
        """),
        {"rne_run_id": rne_run_id},
    ).mappings()
    return [
        OfficialIdentity(
            id=row["id"],
            last_name_normalized=row["last_name_normalized"],
            first_name_normalized=row["first_name_normalized"],
            birth_month=row["birth_month"],
            birth_year=row["birth_year"],
        )
        for row in rows
    ]


def _match_counts(connection: Connection, match_run_id: UUID) -> tuple[int, int]:
    accepted: int = connection.execute(
        text("""
            SELECT count(*) FROM core.official_company_link
            WHERE pipeline_run_id = :run_id
        """),
        {"run_id": match_run_id},
    ).scalar_one()
    audited: int = connection.execute(
        text("""
            SELECT count(*) FROM core.match_audit
            WHERE pipeline_run_id = :run_id
        """),
        {"run_id": match_run_id},
    ).scalar_one()
    return int(accepted), int(audited)


def run_match(
    engine: Engine,
    officer_run_id: UUID,
    rne_run_id: UUID | None = None,
) -> MatchOutcome:
    """Exécute le rapprochement strict de façon idempotente et journalise les rejets."""
    with engine.begin() as connection:
        snapshot = connection.execute(
            text("""
                SELECT code_insee, source_key, source_extracted_at, raw_rows
                FROM staging.company_officer_snapshot
                WHERE pipeline_run_id = :run_id FOR UPDATE
            """),
            {"run_id": officer_run_id},
        ).mappings().one_or_none()
        if snapshot is None:
            raise MatchError(
                "Run dirigeants inconnu : lancer extract dirigeants d’abord."
            )

        code_insee: str = snapshot["code_insee"]
        target_rne_run_id = _resolve_rne_run(connection, code_insee, rne_run_id)

        connection.execute(text("LOCK TABLE core.match_run IN SHARE ROW EXCLUSIVE MODE"))
        existing = connection.execute(
            text("""
                SELECT pipeline_run_id, matched_at FROM core.match_run
                WHERE code_insee = :code_insee
                  AND rne_run_id = :rne_run_id
                  AND officer_snapshot_run_id = :officer_run_id
                  AND matching_rule_version = :rule_version
            """),
            {
                "code_insee": code_insee,
                "rne_run_id": target_rne_run_id,
                "officer_run_id": officer_run_id,
                "rule_version": MATCHING_RULE_VERSION,
            },
        ).mappings().one_or_none()
        if existing is not None and existing["matched_at"] is not None:
            accepted_count, audited_count = _match_counts(
                connection, existing["pipeline_run_id"]
            )
            return MatchOutcome(
                pipeline_run_id=existing["pipeline_run_id"],
                accepted_links=accepted_count,
                audited_rejections=audited_count,
            )

        match_run_id = uuid4()
        connection.execute(
            text("INSERT INTO ops.pipeline_runs (id, status) VALUES (:run_id, 'running')"),
            {"run_id": match_run_id},
        )
        connection.execute(
            text("""
                INSERT INTO core.match_run
                    (pipeline_run_id, code_insee, rne_run_id,
                     officer_snapshot_run_id, matching_rule_version)
                VALUES (:run_id, :code_insee, :rne_run_id, :officer_run_id, :rule_version)
            """),
            {
                "run_id": match_run_id,
                "code_insee": code_insee,
                "rne_run_id": target_rne_run_id,
                "officer_run_id": officer_run_id,
                "rule_version": MATCHING_RULE_VERSION,
            },
        )

        officials = _load_officials(connection, target_rne_run_id)
        accepted, audited = evaluate_candidates(snapshot["raw_rows"], officials)
        source_key: str = snapshot["source_key"]
        source_extracted_at: datetime = snapshot["source_extracted_at"]

        for link in accepted:
            cand = link.candidate
            connection.execute(
                text("""
                    INSERT INTO core.company
                        (pipeline_run_id, siren, denomination, legal_form, naf_code, status,
                         source_key, source_extracted_at)
                    VALUES (:run_id, :siren, :denomination, :legal_form, :naf_code, :status,
                            :source_key, :source_extracted_at)
                    ON CONFLICT (pipeline_run_id, siren) DO UPDATE SET
                        denomination = EXCLUDED.denomination,
                        legal_form = EXCLUDED.legal_form,
                        naf_code = EXCLUDED.naf_code,
                        status = EXCLUDED.status,
                        source_key = EXCLUDED.source_key,
                        source_extracted_at = EXCLUDED.source_extracted_at
                """),
                {
                    "run_id": match_run_id,
                    "siren": cand.siren,
                    "denomination": cand.company_denomination,
                    "legal_form": cand.company_legal_form,
                    "naf_code": cand.company_naf_code,
                    "status": cand.company_status,
                    "source_key": source_key,
                    "source_extracted_at": source_extracted_at,
                },
            )
            connection.execute(
                text("""
                    INSERT INTO core.official_company_link
                        (pipeline_run_id, rne_run_id, officer_snapshot_run_id,
                         official_id, siren, role, started_on,
                         matching_rule_version, source_key, source_extracted_at)
                    VALUES (:run_id, :rne_run_id, :officer_run_id,
                            :official_id, :siren, :role, :started_on,
                            :rule_version, :source_key, :source_extracted_at)
                    ON CONFLICT (pipeline_run_id, official_id, siren, role) DO NOTHING
                """),
                {
                    "run_id": match_run_id,
                    "rne_run_id": target_rne_run_id,
                    "officer_run_id": officer_run_id,
                    "official_id": link.official_id,
                    "siren": cand.siren,
                    "role": cand.role,
                    "started_on": cand.started_on,
                    "rule_version": MATCHING_RULE_VERSION,
                    "source_key": source_key,
                    "source_extracted_at": source_extracted_at,
                },
            )

        for rejection in audited:
            connection.execute(
                text("""
                    INSERT INTO core.match_audit
                        (pipeline_run_id, rne_run_id, officer_snapshot_run_id,
                         code_insee, candidate_key, siren,
                         candidate_last_name_normalized, candidate_first_name_normalized,
                         candidate_birth_month, candidate_birth_year,
                         matched_name_official_count, rejection_reason,
                         matching_rule_version, source_key, source_extracted_at)
                    VALUES (:run_id, :rne_run_id, :officer_run_id,
                            :code_insee, :candidate_key, :siren,
                            :last_norm, :first_norm, :birth_month, :birth_year,
                            :matched_count, :reason,
                            :rule_version, :source_key, :source_extracted_at)
                    ON CONFLICT (pipeline_run_id, candidate_key) DO NOTHING
                """),
                {
                    "run_id": match_run_id,
                    "rne_run_id": target_rne_run_id,
                    "officer_run_id": officer_run_id,
                    "code_insee": code_insee,
                    "candidate_key": rejection.candidate_key,
                    "siren": rejection.siren,
                    "last_norm": rejection.last_name_normalized,
                    "first_norm": rejection.first_name_normalized,
                    "birth_month": rejection.birth_month,
                    "birth_year": rejection.birth_year,
                    "matched_count": rejection.matched_name_official_count,
                    "reason": rejection.rejection_reason,
                    "rule_version": MATCHING_RULE_VERSION,
                    "source_key": source_key,
                    "source_extracted_at": source_extracted_at,
                },
            )

        connection.execute(
            text("UPDATE core.match_run SET matched_at = now() WHERE pipeline_run_id = :run_id"),
            {"run_id": match_run_id},
        )
        accepted_count, audited_count = _match_counts(connection, match_run_id)
        return MatchOutcome(
            pipeline_run_id=match_run_id,
            accepted_links=accepted_count,
            audited_rejections=audited_count,
        )


def is_match_run(engine: Engine, run_id: UUID) -> bool:
    with engine.connect() as connection:
        found = connection.execute(
            text("SELECT 1 FROM core.match_run WHERE pipeline_run_id = :run_id"),
            {"run_id": run_id},
        ).scalar_one_or_none()
        return found is not None


def publish(engine: Engine, run_id: UUID) -> None:
    """Publie atomiquement un run de rapprochement vers public.official_company_links."""
    with engine.begin() as connection:
        row = connection.execute(
            text("""
                SELECT code_insee, rne_run_id, matched_at FROM core.match_run
                WHERE pipeline_run_id = :run_id FOR UPDATE
            """),
            {"run_id": run_id},
        ).mappings().one_or_none()
        if row is None:
            raise MatchError("Run de rapprochement inconnu : lancer match d’abord.")
        if row["matched_at"] is None:
            raise MatchError("Run de rapprochement incomplet : relancer match.")
        active_rne_run: UUID | None = connection.execute(
            text("""
                SELECT pipeline_run_id FROM core.rne_publication
                WHERE code_insee = :code_insee FOR SHARE
            """),
            {"code_insee": row["code_insee"]},
        ).scalar_one_or_none()
        if active_rne_run != row["rne_run_id"]:
            raise MatchError(
                "Le run RNE ciblé par ce rapprochement n’est pas le run RNE publié actif."
            )
        connection.execute(
            text("""
                INSERT INTO core.match_publication (code_insee, pipeline_run_id)
                VALUES (:code_insee, :run_id)
                ON CONFLICT (code_insee) DO UPDATE
                    SET pipeline_run_id = EXCLUDED.pipeline_run_id
                WHERE core.match_publication.pipeline_run_id <> EXCLUDED.pipeline_run_id
            """),
            {"code_insee": row["code_insee"], "run_id": run_id},
        )
        connection.execute(
            text("""
                UPDATE ops.pipeline_runs SET status = 'succeeded', finished_at = now()
                WHERE id = :run_id AND status <> 'succeeded'
            """),
            {"run_id": run_id},
        )
