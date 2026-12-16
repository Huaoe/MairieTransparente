"""Enrichissement foncier d’Auray depuis les fichiers DGFiP 2026."""

import csv
import hashlib
import io
import json
import re
import shutil
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from tempfile import TemporaryFile
from typing import IO
from urllib.request import urlopen
from uuid import UUID, uuid4
from zipfile import BadZipFile, ZipFile

from sqlalchemy import Connection, Engine, text

from mairie_pipeline.rne import AURAY

SOURCE_KEY = "dgfip_majic_2026"
FIXTURE_KEY = "fixture_dgfip_majic_2026"
SOURCE_DATE = date(2026, 1, 1)
ATTACHMENTS = (
    "https://data.economie.gouv.fr/api/v2/catalog/datasets/"
    "fichiers-des-locaux-et-des-parcelles-des-personnes-morales/attachments/"
)
CADASTRE_COLUMNS = (
    "Département", "Code Direction", "Code Commune", "Nom de la commune",
    "Préfixe", "Section", "N° plan",
)
ADDRESS_COLUMNS = (
    "N° voirie", "Indice de répétition", "Code voie MAJIC", "Code voie Rivoli",
    "Nature voie", "Nom voie",
)
OWNERSHIP_COLUMNS = (
    "Code droit", "N° Majic", "N° SIREN", "Groupe personne",
    "Forme juridique", "Forme juridique abrégée", "Dénomination",
)
PARCEL_COLUMNS = (
    *CADASTRE_COLUMNS, *ADDRESS_COLUMNS, "Contenance", "SUF", "Nature culture", "Contenance",
    *(f"{name} - par" for name in OWNERSHIP_COLUMNS),
)
LOCAL_COLUMNS = (
    *CADASTRE_COLUMNS, "Bâtiment", "Entrée", "Niveau", "Porte",
    *ADDRESS_COLUMNS, *OWNERSHIP_COLUMNS,
)
SIREN = re.compile(r"[0-9]{9}")


@dataclass(frozen=True)
class Resource:
    url: str
    member: str
    sha256: str
    columns: tuple[str, ...]


PARCELS = Resource(
    f"{ATTACHMENTS}fichier_des_parcelles_31_a_60_situation_2026zip?download=1",
    "PM_26_NB_560.csv", "4bb97ac46c62c05dc60a1aeb3193ecd7e249119985a3d5647d179445ecd47676",
    PARCEL_COLUMNS,
)
LOCALS = Resource(
    f"{ATTACHMENTS}fichiers_des_locaux_situation_2026zip?download=1",
    "PM_26_B_560.csv", "f49854de70dfba5e86528387533918a3196815149c1283c15b67d5a056ee0f77",
    LOCAL_COLUMNS,
)


class MajicError(Exception):
    """Source ou run MAJIC invalide."""


RawRow = tuple[str, ...]


@dataclass(frozen=True)
class Snapshot:
    parcels: tuple[RawRow, ...]
    locals: tuple[RawRow, ...]
    source_key: str
    source_urls: tuple[str, str]

    def payload(self) -> str:
        return json.dumps(
            {"parcels": self.parcels, "locals": self.locals}, ensure_ascii=False,
        )


def _read_rows(file: IO[bytes], resource: Resource) -> tuple[RawRow, ...]:
    reader = csv.reader(io.TextIOWrapper(file, encoding="utf-8-sig", newline=""), delimiter=";",
                        strict=True)
    if tuple(next(reader, ())) != resource.columns:
        raise MajicError(f"En-tête DGFiP inattendu : {resource.member}.")
    rows = []
    for row in reader:
        if not row:
            continue
        if len(row) != len(resource.columns):
            raise MajicError(f"Ligne DGFiP de longueur inattendue : {resource.member}.")
        if row[0] + row[2] == AURAY:
            rows.append(tuple(row))
    return tuple(sorted(rows))


def _read_archive(file: IO[bytes], resource: Resource) -> tuple[RawRow, ...]:
    digest = hashlib.sha256()
    for chunk in iter(lambda: file.read(1024 * 1024), b""):
        digest.update(chunk)
    if digest.hexdigest() != resource.sha256:
        raise MajicError(f"Archive différente du millésime DGFiP attendu : {resource.member}.")
    file.seek(0)
    with ZipFile(file) as archive:
        members = [
            name for name in archive.namelist() if name.rsplit("/", 1)[-1] == resource.member
        ]
        if len(members) != 1:
            raise MajicError(f"Membre DGFiP manquant ou ambigu : {resource.member}.")
        with archive.open(members[0]) as csv_file:
            return _read_rows(csv_file, resource)


def _read_official(resource: Resource, archive: Path | None) -> tuple[RawRow, ...]:
    if archive is not None:
        with archive.open("rb") as local:
            return _read_archive(local, resource)
    with TemporaryFile() as download, urlopen(resource.url, timeout=90) as response:
        shutil.copyfileobj(response, download)
        download.seek(0)
        return _read_archive(download, resource)


def load_snapshot(
    archives: tuple[Path, Path] | None = None,
    fixture: tuple[Path, Path] | None = None,
) -> Snapshot:
    try:
        if fixture is not None:
            with fixture[0].open("rb") as parcels, fixture[1].open("rb") as locals_file:
                return Snapshot(
                    _read_rows(parcels, PARCELS), _read_rows(locals_file, LOCALS), FIXTURE_KEY,
                    (f"fixture://{fixture[0].name}", f"fixture://{fixture[1].name}"),
                )
        return Snapshot(
            _read_official(PARCELS, archives[0] if archives else None),
            _read_official(LOCALS, archives[1] if archives else None),
            SOURCE_KEY, (PARCELS.url, LOCALS.url),
        )
    except (OSError, ValueError, csv.Error, BadZipFile) as error:
        raise MajicError("Impossible de lire les fichiers DGFiP.") from error


@dataclass
class Parcel:
    surface_m2: int | None = None
    land_uses: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class Right:
    siren: str
    idu: str
    local_reference: str
    right_type: str


def _linked_properties(
    snapshot: Snapshot, accepted_sirens: set[str],
) -> tuple[dict[str, Parcel], dict[Right, str | None]]:
    parcels: dict[str, Parcel] = {}
    rights: dict[Right, str | None] = {}
    inputs: Iterable[tuple[bool, RawRow]] = (
        (is_local, row)
        for is_local, rows in ((False, snapshot.parcels), (True, snapshot.locals))
        for row in rows
    )
    for is_local, row in inputs:
        offset = len(LOCAL_COLUMNS) - len(OWNERSHIP_COLUMNS)
        siren = row[offset + 2]
        if not SIREN.fullmatch(siren) or siren not in accepted_sirens:
            continue
        prefix, section, plan = (part.strip() for part in row[4:7])
        if (not re.fullmatch(r"[0-9]{0,3}", prefix)
                or not re.fullmatch(r"[A-Z0-9]{1,2}", section)
                or not re.fullmatch(r"[0-9]{1,4}", plan)):
            raise MajicError("Référence cadastrale DGFiP invalide.")
        idu = AURAY + prefix.zfill(3) + section.zfill(2) + plan.zfill(4)
        right_type = row[offset].strip()
        if not right_type:
            raise MajicError("Type de droit DGFiP manquant.")
        local_reference = "/".join(part.strip() for part in row[7:11]) if is_local else ""
        start = 11 if is_local else 7
        number, repetition, _, _, road_type, road_name = (
            part.strip() for part in row[start:start + len(ADDRESS_COLUMNS)]
        )
        address = " ".join(filter(None, (number, repetition, road_type, road_name))) or None
        right = Right(siren, idu, local_reference, right_type)
        if right not in rights or (address is not None and rights[right] is None):
            rights[right] = address

        parcel = parcels.setdefault(idu, Parcel())
        if not is_local:
            surface = row[13].strip()
            if surface:
                if not re.fullmatch(r"[0-9]+", surface):
                    raise MajicError("Contenance cadastrale DGFiP invalide.")
                value = int(surface)
                if parcel.surface_m2 is not None and value != parcel.surface_m2:
                    raise MajicError("Contenances cadastrales contradictoires pour une parcelle.")
                parcel.surface_m2 = value
            if land_use := row[15].strip():
                parcel.land_uses.add(land_use)
    return parcels, rights


def _lock_active_match(connection: Connection) -> UUID:
    rne_run: UUID | None = connection.execute(text("""
        SELECT pipeline_run_id FROM core.rne_publication
        WHERE code_insee = :commune FOR SHARE
    """), {"commune": AURAY}).scalar_one_or_none()
    match_run: UUID | None = connection.execute(text("""
        SELECT mp.pipeline_run_id FROM core.match_publication AS mp
        JOIN core.match_run AS mr USING (pipeline_run_id)
        WHERE mp.code_insee = :commune AND mr.rne_run_id = :rne_run FOR UPDATE OF mp
    """), {"commune": AURAY, "rne_run": rne_run}).scalar_one_or_none()
    if match_run is None:
        raise MajicError("Aucun rapprochement publié actif pour Auray.")
    return match_run


def enrich(engine: Engine, snapshot: Snapshot) -> UUID:
    raw_rows = snapshot.payload()
    digest = hashlib.sha256(raw_rows.encode()).hexdigest()
    with engine.begin() as connection:
        match_run = _lock_active_match(connection)
        keys = {
            "commune": AURAY, "match_run": match_run, "source_key": snapshot.source_key,
            "digest": digest,
        }
        existing: UUID | None = connection.execute(text("""
            SELECT pipeline_run_id FROM staging.majic_snapshot
            WHERE code_insee = :commune AND match_run_id = :match_run
              AND source_key = :source_key AND source_sha256 = :digest
        """), keys).scalar_one_or_none()
        if existing is not None:
            return existing

        accepted_sirens: set[str] = set(connection.execute(text("""
            SELECT DISTINCT siren FROM public.official_company_links
            WHERE code_insee = :commune AND pipeline_run_id = :match_run
        """), keys).scalars())
        parcels, rights = _linked_properties(snapshot, accepted_sirens)
        run_id = uuid4()
        connection.execute(text("""
            INSERT INTO ops.pipeline_runs (id, status) VALUES (:run_id, 'running')
        """), {"run_id": run_id})
        connection.execute(text("""
            INSERT INTO staging.majic_snapshot (pipeline_run_id, code_insee, match_run_id,
                source_key, source_urls, source_sha256, source_date, raw_rows)
            VALUES (:run_id, :commune, :match_run, :source_key, :urls, :digest, :source_date,
                CAST(:raw_rows AS jsonb))
        """), {
            **keys, "run_id": run_id, "urls": list(snapshot.source_urls),
            "source_date": SOURCE_DATE, "raw_rows": raw_rows,
        })
        if parcels:
            connection.execute(text("""
                INSERT INTO core.majic_parcel (pipeline_run_id, idu, surface_m2, land_uses)
                VALUES (:run_id, :idu, :surface_m2, :land_uses)
            """), [
                {"run_id": run_id, "idu": idu, "surface_m2": p.surface_m2,
                 "land_uses": sorted(p.land_uses)}
                for idu, p in parcels.items()
            ])
        if rights:
            connection.execute(text("""
                INSERT INTO core.property_right (pipeline_run_id, match_run_id, siren, idu,
                    local_reference, right_type, address)
                VALUES (:run_id, :match_run, :siren, :idu, :local_reference, :right_type, :address)
            """), [
                {"run_id": run_id, "match_run": match_run, "siren": r.siren, "idu": r.idu,
                 "local_reference": r.local_reference, "right_type": r.right_type,
                 "address": address}
                for r, address in rights.items()
            ])
        return run_id


def is_majic_run(engine: Engine, run_id: UUID) -> bool:
    with engine.connect() as connection:
        return connection.execute(text("""
            SELECT 1 FROM staging.majic_snapshot WHERE pipeline_run_id = :run_id
        """), {"run_id": run_id}).scalar_one_or_none() is not None


def publish(engine: Engine, run_id: UUID) -> None:
    with engine.begin() as connection:
        active_match = _lock_active_match(connection)
        match_run = connection.execute(text("""
            SELECT match_run_id FROM staging.majic_snapshot
            WHERE pipeline_run_id = :run_id AND code_insee = :commune
        """), {"run_id": run_id, "commune": AURAY}).scalar_one_or_none()
        if match_run != active_match:
            raise MajicError("Le run MAJIC ne cible pas le rapprochement publié actif.")
        connection.execute(text("""
            INSERT INTO core.majic_publication (code_insee, pipeline_run_id)
            VALUES (:commune, :run_id)
            ON CONFLICT (code_insee) DO UPDATE SET pipeline_run_id = EXCLUDED.pipeline_run_id
            WHERE core.majic_publication.pipeline_run_id <> EXCLUDED.pipeline_run_id
        """), {"commune": AURAY, "run_id": run_id})
        connection.execute(text("""
            UPDATE ops.pipeline_runs SET status = 'succeeded', finished_at = now()
            WHERE id = :run_id AND status <> 'succeeded'
        """), {"run_id": run_id})
