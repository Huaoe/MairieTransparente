import argparse
import sys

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
        commands.add_parser(name, help=description, description=description)
    args = parser.parse_args(argv)

    try:
        require_schema()
    except SchemaError as error:
        print(error, file=sys.stderr)
        return 1

    print(f"L’étape {args.step} n’est pas encore implémentée.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
