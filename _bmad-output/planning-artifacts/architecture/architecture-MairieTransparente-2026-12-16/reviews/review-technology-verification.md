# Review — vérification technologies

**Verdict:** pass. Les technologies nommées ont été vérifiées sur sources publiques récentes le 2026-12-16.

## Versions retenues et vérification

| Technologie | Version retenue | Vérification |
|---|---:|---|
| Node.js | 26.15.0 | LTS courant selon nodejs.org |
| Next.js | 16.5.2 | release sécurité 2026-12-15; minimum Node 20.9 |
| React | 19.3.1 | release officielle facebook/react |
| TypeScript | 7.0.2 | npm latest; Next.js documente le support TypeScript 7 via checker CLI |
| Tailwind CSS | 4.3.5 | release officielle tailwindcss |
| MapLibre GL JS | 6.22.0 | release officielle MapLibre |
| Python | 3.14.11 | maintenance bugfix active selon python.org |
| pandas | 3.1.2 | release officielle pandas |
| GeoPandas | 1.2.1 | PyPI/release officielle |
| SQLAlchemy | 2.1.10 | current release officielle |
| Alembic | 1.20.1 | PyPI/release officielle |
| PostgreSQL | 17.12 | minor courant de la série 17 selon postgresql.org |
| PostGIS | 3.7.0 | release officielle; compatible PostgreSQL 14–19 |
| postgres.js | 4.3.0 | npm/release officielle |
| Caddy | 2.11.9 | release officielle caddyserver |

## Résultat

Aucune technologie liée dans la spine n'est restée uniquement sur mémoire de modèle. `shadcn/ui` n'est pas épinglé: il est traité comme composants générés au scaffold, pas comme dependency runtime critique de cette spine.
