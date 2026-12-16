import csv
import hashlib
import io
import json
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from urllib.request import urlopen
from uuid import UUID, uuid4

from sqlalchemy import Engine, text
from sqlalchemy.engine import Connection, RowMapping

AURAY = "56007"
SOURCE_KEY = "rne_conseillers_municipaux"
SOURCE_URL = "https://www.data.gouv.fr/api/1/datasets/r/d5f400de-ae3f-4966-8cb6-a85c70c6c24a"
COMMUNE = "Code de la commune"
LAST_NAME = "Nom de l'élu"
FIRST_NAME = "Prénom de l'élu"
BIRTH = "Date de naissance"
MANDATE_START = "Date de début du mandat"
FUNCTION = "Libellé de la fonction"
FUNCTION_START = "Date de début de la fonction"
COLUMNS = {COMMUNE, LAST_NAME, FIRST_NAME, BIRTH, MANDATE_START, FUNCTION, FUNCTION_START}


class RneError(Exception):
    """Entrée ou état du traitement RNE invalide."""


@dataclass(frozen=True)
class Mandate:
    kind: str
    label: str
    started_on: date


@dataclass(frozen=True)
class Official:
    identity_key: str
    last_name: str
    first_name: str
    last_name_normalized: str
    first_name_normalized: str
    birth_month: int | None
    birth_year: int | None
    mandates: tuple[Mandate, ...]


def read_source(source_file: Path | None) -> tuple[bytes, str]:
    try:
        if source_file is not None:
            return source_file.read_bytes(), source_file.resolve().as_uri()
        with urlopen(SOURCE_URL, timeout=60) as response:
            return response.read(), response.url
    except OSError:
        raise RneError("Impossible de lire la source RNE.") from None


def pilot_rows(payload: bytes) -> list[dict[str, str]]:
    try:
        with io.TextIOWrapper(io.BytesIO(payload), encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, delimiter=";", strict=True)
            fields = reader.fieldnames or []
            if not COLUMNS.issubset(fields) or len(set(fields)) != len(fields):
                raise RneError("Colonnes du CSV RNE incompatibles.")
            rows = []
            for row in reader:
                if None in row or None in row.values():
                    raise RneError("Structure de ligne du CSV RNE invalide.")
                if row[COMMUNE].strip() == AURAY:
                    rows.append(row)
    except (UnicodeDecodeError, csv.Error):
        raise RneError("CSV RNE illisible.") from None
    if not rows:
        raise RneError("Aucune ligne RNE pour Auray (56007).")
    return rows


def normalize_name(name: str) -> str:
    folded = unicodedata.normalize("NFKD", name.casefold())
    return " ".join("".join(c for c in folded if not unicodedata.combining(c)).split())


def rne_date(value: str) -> date:
    try:
        pattern = "%d/%m/%Y" if "/" in value else "%Y-%m-%d"
        return datetime.strptime(value, pattern).date()
    except ValueError:
        raise RneError("Date invalide dans une ligne RNE d’Auray.") from None


def normalize_row(row: dict[str, str]) -> Official:
    last_name, first_name = row[LAST_NAME].strip(), row[FIRST_NAME].strip()
    last_normalized, first_normalized = normalize_name(last_name), normalize_name(first_name)
    if not last_normalized or not first_normalized:
        raise RneError("Nom ou prénom manquant dans une ligne RNE d’Auray.")
    birth = rne_date(row[BIRTH].strip()) if row[BIRTH].strip() else None
    identity = json.dumps([last_normalized, first_normalized, birth.isoformat() if birth else None])
    mandates = [Mandate("councillor", "Conseiller municipal", rne_date(row[MANDATE_START].strip()))]
    function, function_start = row[FUNCTION].strip(), row[FUNCTION_START].strip()
    if bool(function) != bool(function_start):
        raise RneError("Fonction ou date de fonction manquante dans une ligne RNE d’Auray.")
    if function:
        mandates.append(Mandate("function", function, rne_date(function_start)))
    return Official(
        hashlib.sha256(identity.encode()).hexdigest(), last_name, first_name,
        last_normalized, first_normalized, birth.month if birth else None,
        birth.year if birth else None, tuple(mandates),
    )


def extract(engine: Engine, source_file: Path | None) -> UUID:
    payload, source_url = read_source(source_file)
    rows = pilot_rows(payload)
    digest = hashlib.sha256(payload).hexdigest()
    with engine.begin() as connection:
        connection.execute(text("LOCK TABLE staging.rne_snapshot IN SHARE ROW EXCLUSIVE MODE"))
        previous: UUID | None = connection.execute(text("""
            SELECT pipeline_run_id FROM staging.rne_snapshot
            WHERE source_key = :source_key AND code_insee = :commune AND source_sha256 = :digest
        """), {"source_key": SOURCE_KEY, "commune": AURAY, "digest": digest}).scalar_one_or_none()
        if previous is not None:
            return previous
        run_id = uuid4()
        connection.execute(text("""
            INSERT INTO ops.pipeline_runs (id, status) VALUES (:run_id, 'running')
        """), {"run_id": run_id})
        connection.execute(text("""
            INSERT INTO staging.rne_snapshot
                (pipeline_run_id, code_insee, source_key, source_url, source_sha256, raw_rows)
            VALUES (:run_id, :commune, :source_key, :source_url, :digest, CAST(:raw_rows AS jsonb))
        """), {
            "run_id": run_id, "commune": AURAY, "source_key": SOURCE_KEY, "source_url": source_url,
            "digest": digest, "raw_rows": json.dumps(rows),
        })
    return run_id


def lock_snapshot(connection: Connection, run_id: UUID) -> RowMapping:
    snapshot = connection.execute(text("""
        SELECT code_insee, raw_rows, normalized_at FROM staging.rne_snapshot
        WHERE pipeline_run_id = :run_id AND source_key = :source_key FOR UPDATE
    """), {"run_id": run_id, "source_key": SOURCE_KEY}).mappings().one_or_none()
    if snapshot is None:
        raise RneError("Run RNE inconnu : lancer extract d’abord.")
    return snapshot


def write_core(connection: Connection, run_id: UUID, officials: list[Official]) -> None:
    ids: dict[str, UUID] = {}
    for official in officials:
        if official.identity_key not in ids:
            ids[official.identity_key] = connection.execute(text("""
                INSERT INTO core.elected_official
                    (pipeline_run_id, identity_key, last_name, first_name, last_name_normalized,
                     first_name_normalized, birth_month, birth_year)
                VALUES (:run_id, :key, :last_name, :first_name, :last_normalized,
                        :first_normalized, :birth_month, :birth_year)
                RETURNING id
            """), {
                "run_id": run_id, "key": official.identity_key,
                "last_name": official.last_name, "first_name": official.first_name,
                "last_normalized": official.last_name_normalized,
                "first_normalized": official.first_name_normalized,
                "birth_month": official.birth_month, "birth_year": official.birth_year,
            }).scalar_one()
        connection.execute(text("""
            INSERT INTO core.elected_mandate (official_id, kind, label, started_on)
            VALUES (:official_id, :kind, :label, :started_on)
            ON CONFLICT (official_id, kind, label, started_on) DO NOTHING
        """), [
            {"official_id": ids[official.identity_key], "kind": mandate.kind,
             "label": mandate.label, "started_on": mandate.started_on}
            for mandate in official.mandates
        ])


def normalize(engine: Engine, run_id: UUID) -> None:
    failure: RneError | None = None
    with engine.begin() as connection:
        snapshot = lock_snapshot(connection, run_id)
        if snapshot["normalized_at"] is not None:
            return
        try:
            officials = [normalize_row(row) for row in snapshot["raw_rows"]]
        except RneError as error:
            connection.execute(text("""
                UPDATE ops.pipeline_runs SET status = 'failed', finished_at = now()
                WHERE id = :run_id
            """), {"run_id": run_id})
            failure = error
        else:
            write_core(connection, run_id, officials)
            connection.execute(text("""
                UPDATE staging.rne_snapshot SET normalized_at = now()
                WHERE pipeline_run_id = :run_id
            """), {"run_id": run_id})
            connection.execute(text("""
                UPDATE ops.pipeline_runs SET status = 'running', finished_at = NULL
                WHERE id = :run_id
            """), {"run_id": run_id})
    if failure is not None:
        raise failure


def publish(engine: Engine, run_id: UUID) -> None:
    with engine.begin() as connection:
        snapshot = lock_snapshot(connection, run_id)
        if snapshot["normalized_at"] is None:
            raise RneError("Run RNE non normalisé : lancer normalize d’abord.")
        connection.execute(text("""
            INSERT INTO core.rne_publication (code_insee, pipeline_run_id)
            VALUES (:commune, :run_id)
            ON CONFLICT (code_insee) DO UPDATE SET pipeline_run_id = EXCLUDED.pipeline_run_id
            WHERE core.rne_publication.pipeline_run_id <> EXCLUDED.pipeline_run_id
        """), {"commune": snapshot["code_insee"], "run_id": run_id})
        connection.execute(text("""
            UPDATE ops.pipeline_runs SET status = 'succeeded', finished_at = now()
            WHERE id = :run_id AND status <> 'succeeded'
        """), {"run_id": run_id})
