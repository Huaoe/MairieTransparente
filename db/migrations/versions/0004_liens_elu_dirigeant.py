"""Stocker les dirigeants extraits, liens stricts élu-société et audit interne."""

from alembic import op

revision = "0004_liens_elu_dirigeant"
down_revision = "0003_elus_rne"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE staging.company_officer_snapshot (
            pipeline_run_id uuid PRIMARY KEY REFERENCES ops.pipeline_runs (id),
            code_insee varchar(5) NOT NULL,
            source_key text NOT NULL,
            source_url text NOT NULL,
            source_sha256 char(64) NOT NULL,
            source_extracted_at timestamptz NOT NULL DEFAULT now(),
            raw_rows jsonb NOT NULL,
            UNIQUE (source_key, code_insee, source_sha256),
            UNIQUE (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE TABLE core.match_run (
            pipeline_run_id uuid PRIMARY KEY REFERENCES ops.pipeline_runs (id),
            code_insee varchar(5) NOT NULL,
            rne_run_id uuid NOT NULL,
            officer_snapshot_run_id uuid NOT NULL,
            matching_rule_version text NOT NULL,
            matched_at timestamptz,
            UNIQUE (code_insee, rne_run_id, officer_snapshot_run_id, matching_rule_version),
            UNIQUE (code_insee, pipeline_run_id),
            FOREIGN KEY (code_insee, rne_run_id)
                REFERENCES staging.rne_snapshot (code_insee, pipeline_run_id),
            FOREIGN KEY (code_insee, officer_snapshot_run_id)
                REFERENCES staging.company_officer_snapshot (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE TABLE core.company (
            pipeline_run_id uuid NOT NULL REFERENCES core.match_run (pipeline_run_id),
            siren char(9) NOT NULL CHECK (siren ~ '^[0-9]{9}$'),
            denomination text NOT NULL,
            legal_form text,
            naf_code text,
            status text CHECK (status IS NULL OR status IN ('active', 'ceased')),
            source_key text NOT NULL,
            source_extracted_at timestamptz NOT NULL,
            PRIMARY KEY (pipeline_run_id, siren)
        )
    """)
    op.execute("""
        CREATE TABLE core.official_company_link (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            pipeline_run_id uuid NOT NULL REFERENCES core.match_run (pipeline_run_id),
            rne_run_id uuid NOT NULL REFERENCES staging.rne_snapshot (pipeline_run_id),
            officer_snapshot_run_id uuid NOT NULL
                REFERENCES staging.company_officer_snapshot (pipeline_run_id),
            official_id uuid NOT NULL REFERENCES core.elected_official (id),
            siren char(9) NOT NULL,
            role text NOT NULL,
            started_on date,
            matching_rule_version text NOT NULL,
            source_key text NOT NULL,
            source_extracted_at timestamptz NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (pipeline_run_id, official_id, siren, role),
            FOREIGN KEY (pipeline_run_id, siren)
                REFERENCES core.company (pipeline_run_id, siren)
        )
    """)
    op.execute("""
        CREATE INDEX idx_official_company_link_siren
            ON core.official_company_link (siren)
    """)
    op.execute("""
        CREATE INDEX idx_official_company_link_official_id
            ON core.official_company_link (official_id)
    """)
    op.execute("""
        CREATE TABLE core.match_audit (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            pipeline_run_id uuid NOT NULL REFERENCES core.match_run (pipeline_run_id),
            rne_run_id uuid NOT NULL REFERENCES staging.rne_snapshot (pipeline_run_id),
            officer_snapshot_run_id uuid NOT NULL
                REFERENCES staging.company_officer_snapshot (pipeline_run_id),
            code_insee varchar(5) NOT NULL,
            candidate_key char(64) NOT NULL,
            siren text,
            candidate_last_name_normalized text,
            candidate_first_name_normalized text,
            candidate_birth_month smallint CHECK (
                candidate_birth_month IS NULL OR candidate_birth_month BETWEEN 1 AND 12
            ),
            candidate_birth_year smallint,
            matched_name_official_count integer NOT NULL DEFAULT 0
                CHECK (matched_name_official_count >= 0),
            rejection_reason text NOT NULL CHECK (rejection_reason IN (
                'missing_birth_month',
                'missing_birth_year',
                'missing_birth_date',
                'birth_month_mismatch',
                'birth_year_mismatch',
                'birth_date_mismatch',
                'official_missing_birth_date',
                'ambiguous_official_identity',
                'invalid_candidate'
            )),
            matching_rule_version text NOT NULL,
            source_key text NOT NULL,
            source_extracted_at timestamptz NOT NULL,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (pipeline_run_id, candidate_key)
        )
    """)
    op.execute("""
        CREATE TABLE core.match_publication (
            code_insee varchar(5) PRIMARY KEY,
            pipeline_run_id uuid NOT NULL,
            FOREIGN KEY (code_insee, pipeline_run_id)
                REFERENCES core.match_run (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE VIEW public.official_company_links AS
        SELECT l.id,
               o.code_insee,
               l.official_id,
               l.siren,
               c.denomination AS company_denomination,
               c.legal_form AS company_legal_form,
               c.naf_code AS company_naf_code,
               c.status AS company_status,
               l.role,
               l.started_on,
               l.matching_rule_version,
               l.pipeline_run_id,
               l.source_key,
               l.source_extracted_at
        FROM core.match_publication AS mp
        JOIN core.match_run AS mr USING (pipeline_run_id)
        JOIN core.official_company_link AS l
          ON l.pipeline_run_id = mr.pipeline_run_id
         AND l.rne_run_id = mr.rne_run_id
        JOIN public.elected_officials AS o
          ON o.id = l.official_id
         AND o.code_insee = mp.code_insee
         AND o.pipeline_run_id = mr.rne_run_id
        JOIN core.company AS c
          ON c.pipeline_run_id = l.pipeline_run_id
         AND c.siren = l.siren
    """)


def downgrade() -> None:
    raise NotImplementedError("Utiliser une nouvelle migration ascendante.")
