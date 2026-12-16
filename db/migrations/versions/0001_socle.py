"""Créer les schémas de données et le registre d’exploitation."""

import sqlalchemy as sa
from alembic import op

revision = "0001_socle"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA public")
    op.execute("CREATE SCHEMA staging")
    op.execute("CREATE SCHEMA core")
    op.execute("CREATE SCHEMA ops")

    op.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
    op.execute("GRANT USAGE ON SCHEMA staging, core, public, ops TO mairie_pipeline")
    op.execute("GRANT USAGE ON SCHEMA public TO mairie_web")
    op.execute("GRANT SELECT ON public.alembic_version TO mairie_web, mairie_pipeline")
    op.execute(
        "ALTER DEFAULT PRIVILEGES IN SCHEMA staging, core, public, ops "
        "GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mairie_pipeline"
    )
    op.execute(
        "ALTER DEFAULT PRIVILEGES IN SCHEMA staging, core, public, ops "
        "GRANT USAGE ON SEQUENCES TO mairie_pipeline"
    )
    op.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO mairie_web")

    op.create_table(
        "pipeline_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint(
            "status IN ('running', 'succeeded', 'failed')", name="pipeline_run_status",
        ),
        schema="ops",
    )


def downgrade() -> None:
    raise NotImplementedError("Utiliser une nouvelle migration ascendante.")
