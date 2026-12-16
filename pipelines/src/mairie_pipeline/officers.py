"""Interface et extracteur de candidats dirigeants d’entreprises.

Story 1.4 fournit une implémentation sur fixture locale versionnée (`JsonFileOfficerSource`)
en attendant l’accès bulk national INPI / RNE-entreprises (Story 5.1), qui implémentera le
protocole `OfficerSource` sans modifier le moteur de rapprochement strict (`matching.py`).
"""

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Protocol

DEFAULT_FIXTURE_PATH = (
    Path(__file__).resolve().parents[2] / "fixtures" / "auray_company_officers.json"
)
DEFAULT_SOURCE_KEY = "fixture_inpi_dirigeants_auray"
SIREN_RE = re.compile(r"^[0-9]{9}$")
YYYY_MM_RE = re.compile(r"^([0-9]{4})-([0-9]{2})(?:-[0-9]{2})?$")
YYYY_ONLY_RE = re.compile(r"^([0-9]{4})$")
VALID_STATUSES = {"active", "ceased"}


class OfficerSourceError(Exception):
    """Entrée ou source de candidats dirigeants invalide."""


@dataclass(frozen=True)
class OfficerExtract:
    """Instantané brut produit par une source de candidats dirigeants."""

    code_insee: str
    source_key: str
    source_url: str
    source_sha256: str
    raw_rows: tuple[dict[str, object], ...]


@dataclass(frozen=True)
class OfficerCandidate:
    """Candidat dirigeant typé prêt pour l’évaluation stricte."""

    person_type: str
    siren: str
    company_denomination: str
    company_legal_form: str | None
    company_naf_code: str | None
    company_status: str | None
    role: str
    started_on: date | None
    last_name: str
    first_name: str
    birth_month: int | None
    birth_year: int | None


class OfficerSource(Protocol):
    """Contrat que tout extracteur de dirigeants (dont Story 5.1) doit implémenter."""

    @property
    def source_key(self) -> str: ...

    def extract(self, code_insee: str) -> OfficerExtract: ...


class JsonFileOfficerSource:
    """Source batch sur fichier JSON local (fixture Auray ou export batch rejoué)."""

    def __init__(self, path: Path | None = None) -> None:
        self._path = (path or DEFAULT_FIXTURE_PATH).resolve()
        self._source_key = DEFAULT_SOURCE_KEY

    @property
    def source_key(self) -> str:
        return self._source_key

    def extract(self, code_insee: str) -> OfficerExtract:
        try:
            payload = self._path.read_bytes()
        except OSError:
            raise OfficerSourceError("Impossible de lire la source des dirigeants.") from None

        try:
            data = json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise OfficerSourceError("Fichier JSON des dirigeants illisible.") from None

        if not isinstance(data, dict):
            raise OfficerSourceError("Structure JSON des dirigeants invalide.")

        file_commune = data.get("code_insee")
        if not isinstance(file_commune, str) or file_commune.strip() != code_insee:
            raise OfficerSourceError(
                f"La source des dirigeants ne correspond pas à la commune {code_insee}."
            )

        raw_key = data.get("source_key")
        source_key = raw_key.strip() if isinstance(raw_key, str) and raw_key.strip() else (
            self._source_key
        )
        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not all(isinstance(row, dict) for row in candidates):
            raise OfficerSourceError("Liste des candidats dirigeants invalide.")

        digest = hashlib.sha256(payload).hexdigest()
        return OfficerExtract(
            code_insee=code_insee,
            source_key=source_key,
            source_url=f"fixture://{self._path.name}",
            source_sha256=digest,
            raw_rows=tuple(candidates),
        )


def _optional_str(row: Mapping[str, object], key: str) -> str | None:
    value = row.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"Champ texte invalide : {key}")
    stripped = value.strip()
    return stripped or None


def _parse_birth_parts(row: Mapping[str, object]) -> tuple[int | None, int | None]:
    has_explicit = "birth_month" in row or "birth_year" in row
    if has_explicit:
        raw_month = row.get("birth_month")
        raw_year = row.get("birth_year")
        month: int | None = None
        year: int | None = None
        if raw_month is not None:
            if isinstance(raw_month, bool) or not isinstance(raw_month, int):
                raise ValueError("birth_month invalide")
            if not 1 <= raw_month <= 12:
                raise ValueError("birth_month hors plage")
            month = raw_month
        if raw_year is not None:
            if isinstance(raw_year, bool) or not isinstance(raw_year, int):
                raise ValueError("birth_year invalide")
            if not 1800 <= raw_year <= 2100:
                raise ValueError("birth_year hors plage")
            year = raw_year
        return month, year

    raw_date = row.get("date_de_naissance")
    if raw_date is None:
        return None, None
    if not isinstance(raw_date, str):
        raise ValueError("date_de_naissance invalide")
    cleaned = raw_date.strip()
    if not cleaned or cleaned.upper() in {"[PROTÉGÉ]", "[PROTEGE]"}:
        return None, None

    ym_match = YYYY_MM_RE.match(cleaned)
    if ym_match:
        if len(cleaned) == 10:
            parsed = date.fromisoformat(cleaned)
            year_val, month_val = parsed.year, parsed.month
        else:
            year_val = int(ym_match.group(1))
            month_val = int(ym_match.group(2))
        if not (1800 <= year_val <= 2100 and 1 <= month_val <= 12):
            raise ValueError("date_de_naissance hors plage")
        return month_val, year_val

    y_match = YYYY_ONLY_RE.match(cleaned)
    if y_match:
        year_val = int(y_match.group(1))
        if not 1800 <= year_val <= 2100:
            raise ValueError("date_de_naissance hors plage")
        return None, year_val

    raise ValueError("Format date_de_naissance invalide")


def parse_candidate(row: Mapping[str, object]) -> OfficerCandidate:
    """Valide et type un candidat dirigeant brut ; lève ValueError si mal formé."""
    raw_person_type = _optional_str(row, "person_type") or "natural_person"
    if raw_person_type in {"personne physique", "natural_person"}:
        person_type = "natural_person"
    elif raw_person_type in {"personne morale", "legal_entity"}:
        person_type = "legal_entity"
    else:
        raise ValueError("person_type inconnu")

    siren = _optional_str(row, "siren") or ""
    denomination = _optional_str(row, "denomination") or ""
    role = _optional_str(row, "role") or ""
    if person_type == "legal_entity":
        return OfficerCandidate(
            person_type="legal_entity",
            siren=siren,
            company_denomination=denomination,
            company_legal_form=_optional_str(row, "legal_form"),
            company_naf_code=_optional_str(row, "naf_code"),
            company_status=None,
            role=role,
            started_on=None,
            last_name="",
            first_name="",
            birth_month=None,
            birth_year=None,
        )

    if not SIREN_RE.match(siren) or not denomination or not role:
        raise ValueError("SIREN, dénomination ou rôle invalide")

    status = _optional_str(row, "status")
    if status is not None and status not in VALID_STATUSES:
        raise ValueError("Statut d’entreprise invalide")

    raw_started = _optional_str(row, "started_on")
    started_on = date.fromisoformat(raw_started) if raw_started is not None else None

    last_name = _optional_str(row, "last_name") or ""
    first_name = _optional_str(row, "first_name") or ""
    if not last_name or not first_name:
        raise ValueError("Nom ou prénom manquant")

    birth_month, birth_year = _parse_birth_parts(row)
    return OfficerCandidate(
        person_type="natural_person",
        siren=siren,
        company_denomination=denomination,
        company_legal_form=_optional_str(row, "legal_form"),
        company_naf_code=_optional_str(row, "naf_code"),
        company_status=status,
        role=role,
        started_on=started_on,
        last_name=last_name,
        first_name=first_name,
        birth_month=birth_month,
        birth_year=birth_year,
    )
