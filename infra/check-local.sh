#!/usr/bin/env bash
set -euo pipefail

compose=(docker compose -f infra/docker-compose.yml "$@")
psql=("${compose[@]}" exec -T db psql -X -v ON_ERROR_STOP=1 -U mairie_migration)

schemas=$("${psql[@]}" -d mairie -Atc "
  SELECT string_agg(nspname, ',' ORDER BY nspname)
  FROM pg_namespace WHERE nspname IN ('staging', 'core', 'public', 'ops')")
[[ "$schemas" == core,ops,public,staging ]]
pg=$("${psql[@]}" -d mairie -Atc "SHOW server_version_num")
postgis=$("${psql[@]}" -d mairie -Atc "SELECT postgis_lib_version()")
[[ "$pg" == 170012 && "$postgis" == 3.7.0 ]]
echo "Schémas : $schemas ; PostgreSQL 17.12 ; PostGIS $postgis"
revision=$("${psql[@]}" -d mairie -Atc "SELECT version_num FROM public.alembic_version")
[[ "$revision" == "$(<db/schema-version)" ]]
echo "Révision Alembic appliquée : $revision"

address=$("${compose[@]}" port caddy 80)
health=$(curl --fail --silent --show-error "http://$address/api/health")
[[ "$health" == '{"status":"ok"}' ]]
echo "Santé web : $health"

help=$("${compose[@]}" run --rm --no-deps pipeline mairie-pipeline --help)
[[ "$help" == *'{extract,normalize,match,enrich,publish}'* ]]
printf '%s\n' "$help"

isolated_db="mairie_revision_test_$$"
"${psql[@]}" -d postgres -c "CREATE DATABASE $isolated_db"
trap '"${psql[@]}" -d postgres -c "DROP DATABASE $isolated_db WITH (FORCE)"' EXIT
"${psql[@]}" -d "$isolated_db" <<'SQL'
CREATE TABLE public.alembic_version (version_num varchar(32) PRIMARY KEY);
INSERT INTO public.alembic_version VALUES ('revision_incompatible');
GRANT SELECT ON public.alembic_version TO mairie_web, mairie_pipeline;
SQL

assert_refuses() {
  local name=$1 output status=0
  shift
  output=$(timeout 30s "${compose[@]}" run --rm --no-deps "$@" 2>&1) || status=$?
  if [[ "$status" != 1 || "$output" != *"Révision de schéma incompatible"* ]]; then
    printf '%s : refus attendu (code 1), reçu %s\n%s\n' "$name" "$status" "$output" >&2
    return 1
  fi
  printf '%s : révision incompatible refusée (code %s)\n' "$name" "$status"
}

assert_refuses Web web sh -c '
  export WEB_DATABASE_URL="${WEB_DATABASE_URL%/*}/$1"
  exec npm start
' sh "$isolated_db"
assert_refuses Pipeline pipeline sh -c '
  export PIPELINE_DATABASE_URL="${PIPELINE_DATABASE_URL%/*}/$1"
  exec mairie-pipeline extract
' sh "$isolated_db"
