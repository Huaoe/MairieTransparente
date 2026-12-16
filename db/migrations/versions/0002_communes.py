"""Stocker le référentiel communal et exposer son modèle de recherche."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_communes"
down_revision = "0001_socle"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "commune_imports",
        sa.Column("pipeline_run_id", sa.Uuid(), sa.ForeignKey("ops.pipeline_runs.id"),
                  primary_key=True),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("source_sha256", sa.String(64), nullable=False),
        sa.Column("extracted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        schema="staging",
    )
    op.create_table(
        "communes",
        sa.Column("code_insee", sa.String(5), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("search_name", sa.Text(collation="C"), nullable=False),
        sa.Column("postal_codes", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("department_code", sa.String(3), nullable=False),
        sa.Column("epci_code", sa.String(9)),
        sa.Column("population", sa.Integer()),
        sa.Column(
            "pipeline_run_id", sa.Uuid(), sa.ForeignKey("staging.commune_imports.pipeline_run_id"),
            nullable=False,
        ),
        schema="core",
    )
    op.create_index("communes_search_name_idx", "communes", ["search_name"], schema="core")
    op.create_index(
        "communes_postal_codes_idx", "communes", ["postal_codes"],
        schema="core", postgresql_using="gin",
    )
    op.execute("""
        CREATE VIEW public.communes AS
        SELECT c.code_insee, c.name, c.search_name, c.postal_codes, c.department_code,
               c.epci_code, c.population, c.pipeline_run_id,
               i.source_url, i.source_sha256, i.extracted_at
        FROM core.communes c
        JOIN staging.commune_imports i USING (pipeline_run_id)
    """)
    op.execute("REVOKE INSERT, UPDATE, DELETE ON public.communes FROM mairie_pipeline")


def downgrade() -> None:
    raise NotImplementedError("Utiliser une nouvelle migration ascendante.")
