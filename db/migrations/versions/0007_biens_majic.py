"""Publier les droits MAJIC et les surfaces communales dédupliquées."""

from alembic import op

revision = "0007_biens_majic"
down_revision = "0006_commune_summary"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE staging.majic_snapshot (
            pipeline_run_id uuid PRIMARY KEY REFERENCES ops.pipeline_runs (id),
            code_insee varchar(5) NOT NULL,
            match_run_id uuid NOT NULL,
            source_key text NOT NULL,
            source_urls text[] NOT NULL,
            source_sha256 char(64) NOT NULL,
            source_date date NOT NULL,
            source_extracted_at timestamptz NOT NULL DEFAULT now(),
            raw_rows jsonb NOT NULL,
            UNIQUE (code_insee, pipeline_run_id),
            UNIQUE (pipeline_run_id, match_run_id),
            UNIQUE (code_insee, match_run_id, source_key, source_sha256),
            FOREIGN KEY (code_insee, match_run_id)
                REFERENCES core.match_run (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE TABLE core.majic_parcel (
            pipeline_run_id uuid NOT NULL REFERENCES staging.majic_snapshot (pipeline_run_id),
            idu char(14) NOT NULL,
            surface_m2 bigint CHECK (surface_m2 >= 0),
            land_uses text[] NOT NULL,
            PRIMARY KEY (pipeline_run_id, idu)
        )
    """)
    op.execute("""
        CREATE TABLE core.property_right (
            pipeline_run_id uuid NOT NULL,
            match_run_id uuid NOT NULL,
            siren char(9) NOT NULL,
            idu char(14) NOT NULL,
            local_reference text NOT NULL,
            right_type text NOT NULL,
            address text,
            PRIMARY KEY (pipeline_run_id, idu, siren, local_reference, right_type),
            FOREIGN KEY (pipeline_run_id, idu)
                REFERENCES core.majic_parcel (pipeline_run_id, idu),
            FOREIGN KEY (pipeline_run_id, match_run_id)
                REFERENCES staging.majic_snapshot (pipeline_run_id, match_run_id),
            FOREIGN KEY (match_run_id, siren)
                REFERENCES core.company (pipeline_run_id, siren)
        )
    """)
    op.execute("""
        CREATE TABLE core.majic_publication (
            code_insee varchar(5) PRIMARY KEY,
            pipeline_run_id uuid NOT NULL,
            FOREIGN KEY (code_insee, pipeline_run_id)
                REFERENCES staging.majic_snapshot (code_insee, pipeline_run_id)
        )
    """)
    op.execute("""
        CREATE VIEW core.active_match_run AS
        SELECT mp.code_insee, mr.pipeline_run_id, os.source_key, os.source_extracted_at
        FROM core.match_publication AS mp
        JOIN core.match_run AS mr USING (pipeline_run_id)
        JOIN core.rne_publication AS rp
          ON rp.code_insee = mp.code_insee AND rp.pipeline_run_id = mr.rne_run_id
        JOIN staging.company_officer_snapshot AS os
          ON os.pipeline_run_id = mr.officer_snapshot_run_id
    """)
    op.execute("""
        CREATE VIEW core.active_majic_snapshot AS
        SELECT p.code_insee, s.pipeline_run_id, s.match_run_id, s.source_key,
               s.source_date, s.source_extracted_at
        FROM core.majic_publication AS p
        JOIN staging.majic_snapshot AS s USING (pipeline_run_id)
        JOIN core.active_match_run AS m
          ON m.code_insee = p.code_insee AND m.pipeline_run_id = s.match_run_id
    """)
    op.execute("""
        CREATE VIEW public.majic_parcels AS
        SELECT s.code_insee, p.idu, p.surface_m2, p.land_uses, s.pipeline_run_id,
               s.source_key, s.source_date, s.source_extracted_at
        FROM core.active_majic_snapshot AS s
        JOIN core.majic_parcel AS p USING (pipeline_run_id)
    """)
    op.execute("""
        CREATE VIEW public.property_rights AS
        SELECT p.code_insee, r.siren, r.idu, r.address,
               CASE WHEN r.local_reference = '' THEN p.surface_m2 END AS surface_m2, r.right_type,
               CASE WHEN r.local_reference = '' THEN 'parcelle' ELSE 'local' END AS property_nature,
               NULLIF(r.local_reference, '') AS local_reference,
               p.land_uses, r.match_run_id, p.pipeline_run_id,
               p.source_key, p.source_date, p.source_extracted_at
        FROM public.majic_parcels AS p
        JOIN core.property_right AS r USING (pipeline_run_id, idu)
    """)
    op.execute("""
        CREATE OR REPLACE VIEW public.commune_summary AS
        SELECT c.code_insee, c.name, rne.total_officials,
               inpi.officials_with_private_mandate, inpi.linked_companies_count,
               dgfip.deduplicated_surface_m2,
               rne.source AS rne, inpi.source AS inpi, dgfip.source AS dgfip
        FROM public.communes AS c
        LEFT JOIN LATERAL (
            SELECT (SELECT count(*)::integer FROM public.elected_officials AS o
                    WHERE o.code_insee = c.code_insee) AS total_officials,
                   jsonb_build_object(
                       'source_key', s.source_key,
                       'source_extracted_at', to_char(s.source_extracted_at AT TIME ZONE 'UTC',
                           'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
                       'pipeline_run_id', p.pipeline_run_id
                   ) AS source
            FROM core.rne_publication AS p
            JOIN staging.rne_snapshot AS s USING (pipeline_run_id)
            WHERE p.code_insee = c.code_insee
        ) AS rne ON true
        LEFT JOIN LATERAL (
            SELECT links.officials_with_private_mandate, links.linked_companies_count,
                   jsonb_build_object(
                       'source_key', m.source_key,
                       'source_extracted_at', to_char(m.source_extracted_at AT TIME ZONE 'UTC',
                           'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
                       'pipeline_run_id', m.pipeline_run_id
                   ) AS source
            FROM core.active_match_run AS m
            CROSS JOIN LATERAL (
                SELECT count(DISTINCT l.official_id)::integer AS officials_with_private_mandate,
                       count(DISTINCT l.siren)::integer AS linked_companies_count
                FROM public.official_company_links AS l
                WHERE l.code_insee = m.code_insee AND l.pipeline_run_id = m.pipeline_run_id
            ) AS links
            WHERE m.code_insee = c.code_insee
        ) AS inpi ON true
        LEFT JOIN LATERAL (
            SELECT (SELECT coalesce(sum(p.surface_m2), 0)::double precision
                    FROM public.majic_parcels AS p
                    WHERE p.code_insee = c.code_insee) AS deduplicated_surface_m2,
                   jsonb_build_object(
                       'source_key', s.source_key,
                       'source_extracted_at', to_char(s.source_extracted_at AT TIME ZONE 'UTC',
                           'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
                       'source_date', s.source_date, 'pipeline_run_id', s.pipeline_run_id
                   ) AS source
            FROM core.active_majic_snapshot AS s
            WHERE s.code_insee = c.code_insee
        ) AS dgfip ON true
    """)


def downgrade() -> None:
    raise NotImplementedError("Utiliser une nouvelle migration ascendante.")
