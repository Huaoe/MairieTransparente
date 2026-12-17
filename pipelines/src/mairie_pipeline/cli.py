import argparse
import json
import sys
from pathlib import Path
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError

from mairie_pipeline import majic, matching, rne
from mairie_pipeline.communes import import_communes
from mairie_pipeline.officers import JsonFileOfficerSource, OfficerSourceError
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
            dirigeants = sources.add_parser(
                "dirigeants", help="Extraire les candidats dirigeants d’entreprises.",
            )
            dirigeants.add_argument(
                "--input", type=Path, help="Fixture ou export JSON local des dirigeants.",
            )
        elif name in {"normalize", "publish"}:
            command.add_argument("--run-id", type=UUID, help="Identifiant renvoyé par l’étape.")
        elif name == "match":
            command.add_argument(
                "--run-id", type=UUID, help="Identifiant renvoyé par extract dirigeants.",
            )
            command.add_argument(
                "--rne-run-id",
                type=UUID,
                help="Run RNE cible (par défaut le run RNE publié actif).",
            )
        elif name == "enrich":
            inputs = command.add_mutually_exclusive_group()
            inputs.add_argument(
                "--archives", type=Path, nargs=2, metavar=("PARCELLES", "LOCAUX"),
                help="Rejouer les deux ZIP DGFiP 2026 vérifiés, sans téléchargement.",
            )
            inputs.add_argument(
                "--fixture", type=Path, nargs=2, metavar=("PARCELLES", "LOCAUX"),
                help="Rejouer deux CSV de test dans le format DGFiP.",
            )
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

    if args.step == "extract" and args.source == "dirigeants" and args.source_file is not None:
        parser.error("--source-file est réservé à l’extraction du RNE.")

    try:
        engine = database()
        if args.step == "extract" and args.source == "dirigeants":
            run_id = matching.extract_officers(engine, JsonFileOfficerSource(args.input))
            print(json.dumps({
                "step": "extract", "source": "dirigeants", "pipeline_run_id": str(run_id),
            }))
            return 0
        if args.step == "extract":
            run_id = rne.extract(engine, args.source_file)
        elif args.step == "enrich":
            archives = (args.archives[0], args.archives[1]) if args.archives else None
            fixture = (args.fixture[0], args.fixture[1]) if args.fixture else None
            run_id = majic.enrich(engine, majic.load_snapshot(archives, fixture))
        elif args.step == "match":
            if args.run_id is None:
                raise matching.MatchError(
                    "Indiquer --run-id avec l’identifiant renvoyé par extract dirigeants."
                )
            outcome = matching.run_match(engine, args.run_id, args.rne_run_id)
            print(json.dumps({
                "step": "match",
                "pipeline_run_id": str(outcome.pipeline_run_id),
                "accepted_links": outcome.accepted_links,
                "audited_rejections": outcome.audited_rejections,
            }))
            return 0
        else:
            run_id = args.run_id
            if run_id is None:
                raise rne.RneError("Indiquer --run-id avec l’identifiant renvoyé par extract.")
            if args.step == "normalize":
                rne.normalize(engine, run_id)
            elif majic.is_majic_run(engine, run_id):
                majic.publish(engine, run_id)
            elif matching.is_match_run(engine, run_id):
                matching.publish(engine, run_id)
            else:
                rne.publish(engine, run_id)
    except (rne.RneError, OfficerSourceError, matching.MatchError, majic.MajicError) as error:
        print(error, file=sys.stderr)
        return 1
    except SQLAlchemyError:
        print("Échec de l’opération en base.", file=sys.stderr)
        return 1

    print(json.dumps({"step": args.step, "pipeline_run_id": str(run_id)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
