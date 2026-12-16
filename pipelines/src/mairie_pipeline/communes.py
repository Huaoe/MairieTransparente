import hashlib
import json
import os
import re
import sys
import unicodedata
from datetime import UTC, datetime
from http.client import HTTPException
from pathlib import Path
from typing import TypedDict
from urllib.request import urlopen
from uuid import uuid4

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

SOURCE_URL = (
    "https://geo.api.gouv.fr/communes"
    "?fields=nom,code,codesPostaux,codeDepartement,codeEpci,population&format=json"
)
LOCAL_SOURCE = "urn:mairietransparente:communes:rejeu-local"
MAX_BYTES = 16 * 1024 * 1024


class Commune(TypedDict):
    code_insee: str
    name: str
    search_name: str
    postal_codes: list[str]
    department_code: str
    epci_code: str | None
    population: int | None


def normalize_name(name: str) -> str:
    return "".join(
        char for char in unicodedata.normalize("NFD", name.lower())
        if not unicodedata.category(char).startswith("M")
    ).replace("’", "'")


def identifier(value: object, pattern: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError("Identifiant communal invalide.")
    return value


def parse_communes(payload: object) -> list[Commune]:
    if not isinstance(payload, list) or not payload:
        raise ValueError("Le référentiel communal doit être une liste non vide.")
    communes: list[Commune] = []
    seen: set[str] = set()
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("Commune invalide.")
        code = identifier(item.get("code"), r"[0-9]{5}|2[AB][0-9]{3}")
        if code in seen:
            raise ValueError("Code INSEE dupliqué.")
        seen.add(code)
        name = item.get("nom")
        postal = item.get("codesPostaux")
        if not isinstance(name, str) or not name.strip() or not isinstance(postal, list):
            raise ValueError("Nom ou codes postaux invalides.")
        epci = item.get("codeEpci")
        population = item.get("population")
        if population is not None and (type(population) is not int or population < 0):
            raise ValueError("Population invalide.")
        communes.append({
            "code_insee": code,
            "name": name.strip(),
            "search_name": normalize_name(name.strip()),
            "postal_codes": sorted({identifier(value, r"[0-9]{5}") for value in postal}),
            "department_code": identifier(item.get("codeDepartement"), r"[0-9]{2,3}|2[AB]"),
            "epci_code": identifier(epci, r"[0-9]{9}") if epci is not None else None,
            "population": population,
        })
    return communes


def read_source(path: Path | None) -> bytes:
    payload: bytes
    if path is None:
        with urlopen(SOURCE_URL, timeout=30) as response:
            payload = response.read(MAX_BYTES + 1)
    else:
        with path.open("rb") as source:
            payload = source.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Référentiel communal trop volumineux.")
    return payload


def log_run(run_id: str, status: str, *, count: int | None = None) -> None:
    event = {"pipeline_run_id": run_id, "step": "extract communes", "status": status}
    if count is None:
        print(json.dumps(event), file=sys.stderr)
    else:
        print(json.dumps({**event, "communes": count}))


def import_communes(path: Path | None) -> int:
    run_id = str(uuid4())
    engine = create_engine(
        os.environ["PIPELINE_DATABASE_URL"],
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )
    try:
        with engine.begin() as connection:
            connection.execute(
                text("INSERT INTO ops.pipeline_runs (id, status) VALUES (:run_id, 'running')"),
                {"run_id": run_id},
            )
        source = read_source(path)
        extracted_at = datetime.now(UTC) if path is None else None
        communes = parse_communes(json.loads(source.decode("utf-8")))
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO staging.commune_imports
                    (pipeline_run_id, source_url, source_sha256, extracted_at, payload)
                VALUES (:run_id, :source_url, :sha256, :extracted_at, :payload)
            """), {
                "run_id": run_id,
                "source_url": SOURCE_URL if path is None else LOCAL_SOURCE,
                "sha256": hashlib.sha256(source).hexdigest(),
                "extracted_at": extracted_at,
                "payload": source,
            })
            connection.execute(text("""
                INSERT INTO core.communes (
                    code_insee, name, search_name, postal_codes, department_code, epci_code,
                    population, pipeline_run_id
                ) VALUES (
                    :code_insee, :name, :search_name, :postal_codes, :department_code, :epci_code,
                    :population, :pipeline_run_id
                )
                ON CONFLICT (code_insee) DO UPDATE SET
                    name = EXCLUDED.name,
                    search_name = EXCLUDED.search_name,
                    postal_codes = EXCLUDED.postal_codes,
                    department_code = EXCLUDED.department_code,
                    epci_code = EXCLUDED.epci_code,
                    population = EXCLUDED.population,
                    pipeline_run_id = EXCLUDED.pipeline_run_id
            """), [{**commune, "pipeline_run_id": run_id} for commune in communes])
            connection.execute(text("""
                UPDATE ops.pipeline_runs SET status = 'succeeded', finished_at = now()
                WHERE id = :run_id
            """), {"run_id": run_id})
    except (HTTPException, OSError, ValueError, SQLAlchemyError):
        try:
            with engine.begin() as connection:
                connection.execute(text("""
                    UPDATE ops.pipeline_runs SET status = 'failed', finished_at = now()
                    WHERE id = :run_id
                """), {"run_id": run_id})
        except SQLAlchemyError:
            pass
        log_run(run_id, "failed")
        return 1
    finally:
        engine.dispose()
    log_run(run_id, "succeeded", count=len(communes))
    return 0
