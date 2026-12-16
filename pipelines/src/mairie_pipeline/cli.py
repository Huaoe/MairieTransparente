import argparse
import sys
from pathlib import Path

from mairie_pipeline.communes import import_communes
from mairie_pipeline.schema import SchemaError, require_schema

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
            sources = command.add_subparsers(dest="source", title="sources")
            communes = sources.add_parser("communes", help="Importer le référentiel communal.")
            communes.add_argument("--input", type=Path, help="Rejouer un export JSON local.")
    args = parser.parse_args(argv)

    try:
        require_schema()
    except SchemaError as error:
        print(error, file=sys.stderr)
        return 1

    if args.step == "extract" and args.source == "communes":
        return import_communes(args.input)

    print(f"L’étape {args.step} n’est pas encore implémentée.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
