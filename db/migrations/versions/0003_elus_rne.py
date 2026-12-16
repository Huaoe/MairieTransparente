"""Stocker et publier les élus municipaux du RNE."""

from alembic import op

revision = "0003_elus_rne"
down_revision = "0002_communes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE staging.rne_snapshot (
            pipeline_run_id uuid PRIMARY KEY REFERENCES ops.pipeline_runs (id),
            code_insee varchar(5) NOT NULL,
            source_key text NOT NULL,
            source_url text NOT NULL,
            source_sha256 char(64) NOT NULL,
            source_extracted_at timestamptz NOT NULL DEFAULT now(),
            raw_rows jsonb NOT NULL,
            normalized_at timestamptz,
            UNIQUE (source_key, code_insee, source_sha256),
            UNIQUE (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE TABLE core.elected_official (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            pipeline_run_id uuid NOT NULL REFERENCES staging.rne_snapshot (pipeline_run_id),
            identity_key char(64) NOT NULL,
            last_name text NOT NULL,
            first_name text NOT NULL,
            last_name_normalized text NOT NULL,
            first_name_normalized text NOT NULL,
            birth_month smallint,
            birth_year smallint,
            UNIQUE (pipeline_run_id, identity_key),
            CHECK ((birth_month IS NULL) = (birth_year IS NULL)),
            CHECK (birth_month BETWEEN 1 AND 12)
        )
    """)
    op.execute("""
        CREATE TABLE core.elected_mandate (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            official_id uuid NOT NULL REFERENCES core.elected_official (id),
            kind text NOT NULL CHECK (kind IN ('councillor', 'function')),
            label text NOT NULL,
            started_on date NOT NULL,
            UNIQUE (official_id, kind, label, started_on)
        )
    """)
    op.execute("""
        CREATE TABLE core.rne_publication (
            code_insee varchar(5) PRIMARY KEY,
            pipeline_run_id uuid NOT NULL,
            FOREIGN KEY (code_insee, pipeline_run_id)
                REFERENCES staging.rne_snapshot (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE VIEW public.elected_officials AS
        SELECT o.id, p.code_insee, o.last_name, o.first_name, o.pipeline_run_id,
               s.source_key, s.source_extracted_at
        FROM core.rne_publication AS p
        JOIN core.elected_official AS o USING (pipeline_run_id)
        JOIN staging.rne_snapshot AS s USING (pipeline_run_id)
    """)
    op.execute("""
        CREATE VIEW public.elected_mandates AS
        SELECT m.id, m.official_id, o.code_insee, m.kind, m.label, m.started_on,
               o.pipeline_run_id, o.source_key, o.source_extracted_at
        FROM public.elected_officials AS o
        JOIN core.elected_mandate AS m ON m.official_id = o.id
    """)


def downgrade() -> None:
    raise NotImplementedError("Utiliser une nouvelle migration ascendante.")
