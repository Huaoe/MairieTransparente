"""Exposer les agrégats communaux et la lignée des sources publiées."""

from alembic import op

revision = "0006_commune_summary"
down_revision = "0004_liens_elu_dirigeant"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE VIEW public.commune_summary AS
        SELECT c.code_insee, c.name, rne.total_officials,
               NULL::integer AS officials_with_private_mandate,
               NULL::integer AS linked_companies_count,
               NULL::double precision AS deduplicated_surface_m2,
               rne.source AS rne, NULL::jsonb AS inpi, NULL::jsonb AS dgfip
        FROM public.communes AS c
        LEFT JOIN LATERAL (
            SELECT count(*)::integer AS total_officials,
                   jsonb_build_object(
                       'source_key', o.source_key,
                       'source_extracted_at', to_char(
                           o.source_extracted_at AT TIME ZONE 'UTC',
                           'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'
                       ),
                       'pipeline_run_id', o.pipeline_run_id
                   ) AS source
            FROM public.elected_officials AS o
            WHERE o.code_insee = c.code_insee
            GROUP BY o.pipeline_run_id, o.source_key, o.source_extracted_at
        ) AS rne ON true
    """)


def downgrade() -> None:
    raise NotImplementedError("Utiliser une nouvelle migration ascendante.")
