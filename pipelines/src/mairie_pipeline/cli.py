import argparse
import json
import sys
from pathlib import Path
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError

from mairie_pipeline import rne
from mairie_pipeline.communes import import_communes
from mairie_pipeline.schema import SchemaError, database, require_schema

STEPS = {
    "extract": "Extraire les sources officielles.",
    "normalize": "Normaliser les données extraites.",
    "match": "Rapprocher les identités selon les règles strictes.",
    "enrich": "Enrichir avec les données foncières.",
    "publish": "Publier les données validées.",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mairie-pipeline", description="Pipeline batch de MairieTransparente",
    )
    commands = parser.add_subparsers(dest="step", required=True, title="étapes")
    for name, description in STEPS.items():
        command = commands.add_parser(name, help=description, description=description)
        if name == "extract":
            command.add_argument("--source-file", type=Path, help="CSV RNE local à rejouer.")
            sources = command.add_subparsers(dest="source", title="sources")
            communes = sources.add_parser("communes", help="Importer le référentiel communal.")
            communes.add_argument("--input", type=Path, help="Rejouer un export JSON local.")
        elif name in {"normalize", "publish"}:
            command.add_argument("--run-id", type=UUID, help="Identifiant renvoyé par extract.")
    args = parser.parse_args(argv)

    try:
        require_schema()
    except SchemaError as error:
        print(error, file=sys.stderr)
        return 1

    if args.step == "extract" and args.source == "communes":
        if args.source_file is not None:
            parser.error("--source-file est réservé à l’extraction du RNE.")
        return import_communes(args.input)

    if args.step in {"match", "enrich"}:
        print(f"L’étape {args.step} n’est pas encore implémentée.", file=sys.stderr)
        return 2
    try:
        engine = database()
        if args.step == "extract":
            run_id = rne.extract(engine, args.source_file)
        else:
            run_id = args.run_id
            if run_id is None:
                raise rne.RneError("Indiquer --run-id avec l’identifiant renvoyé par extract.")
            if args.step == "normalize":
                rne.normalize(engine, run_id)
            else:
                rne.publish(engine, run_id)
    except rne.RneError as error:
        print(error, file=sys.stderr)
        return 1
    except SQLAlchemyError:
        print("Échec de l’opération RNE en base.", file=sys.stderr)
        return 1

    print(json.dumps({"step": args.step, "pipeline_run_id": str(run_id)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
