---
name: MairieTransparente
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters batch-first avec read model public en lecture seule
scope: MVP web, pipeline data, persistance spatiale, exposition publique et exploitation initiale
status: final
created: 2026-12-16
updated: 2026-12-16
binds:
  - CAP-1
  - CAP-2
  - CAP-3
  - CAP-4
  - CAP-5
  - CAP-6
  - CAP-7
sources:
  - ../../prd-transparence-locale.md
  - ../../../specs/spec-transparence-locale/SPEC.md
  - ../../ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md
  - ../../ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md
companions:
  - ../../ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md
  - ../../ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md
---

# Architecture Spine — MairieTransparente

## Design Paradigm

**Pipes-and-filters batch-first, avec read model public en lecture seule.** Les sources publiques sont extraites, normalisées, croisées puis publiées par un pipeline rejouable. L'application web ne reconstruit jamais ces vérités à la volée : elle lit un modèle déjà publié, sert la carte et enregistre uniquement des demandes de rectification isolées.

```mermaid
flowchart LR
  Sources["Sources Open Data"] --> Extract["extract"]
  Extract --> Normalize["normalize"]
  Normalize --> Match["match"]
  Match --> Enrich["enrich"]
  Enrich --> Publish["publish"]
  Publish --> PublicRead["public read model"]
  PublicRead --> Api["web api"]
  Api --> Web["web app"]
  Web --> RectificationApi["rectification endpoint"]
  RectificationApi --> Rectification["rectification_requests"]
```

## Invariants & Rules

### AD-1 — Le runtime web ne croise jamais les sources externes

- **Binds:** CAP-1, CAP-2, CAP-3, CAP-4, CAP-5, CAP-6, CAP-7
- **Prevents:** des appels live divergents vers RNE/INPI/DGFiP/Cadastre, une latence ingouvernable et des résultats non rejouables.
- **Rule:** toute donnée affichée publiquement provient d'une table ou vue publiée par un `pipeline_run`; les API web ne font aucun appel synchrone aux sources Open Data.

### AD-2 — PostgreSQL/PostGIS possède les données et leurs frontières de schéma

- **Binds:** CAP-2, CAP-3, CAP-4, CAP-5, CAP-7
- **Prevents:** deux magasins concurrents de vérité, des corrections SQL opaques et des géométries dupliquées sans provenance.
- **Rule:** `staging` contient les imports bruts et champs restreints, `core` contient les entités normalisées et le graphe interne, `public` contient exclusivement les vues/tables publiables. Seul le pipeline écrit dans ces trois schémas; le web ne lit que `public` et n'écrit que dans `ops.rectification_requests`.

### AD-3 — Le rapprochement élu-dirigeant est strict et non probabiliste

- **Binds:** CAP-2, CAP-4, CAP-5, CAP-7
- **Prevents:** homonymes affichés comme liens avérés, règles de matching dispersées entre API et UI, faux positifs difficilement révocables.
- **Rule:** seul l'étage `match` du pipeline peut créer `core.official_company_link`; il exige concordance stricte du nom normalisé, prénom normalisé, mois et année de naissance. Tout candidat incertain part en audit interne sans publication. Le jour exact et le mois de naissance ne quittent jamais `staging`/`core`; `public` expose au maximum l'année.

### AD-4 — Chaque fait publié porte sa lignée

- **Binds:** CAP-6, CAP-7
- **Prevents:** données impossibles à dater, correction sans trace, interface incapable d'expliquer la fraîcheur d'une information.
- **Rule:** chaque ligne publiée porte `pipeline_run_id`, `source_key`, `source_published_at` ou `source_extracted_at`; chaque réponse agrégée expose les dates par source. Une correction manuelle est une nouvelle révision publiée, jamais une mutation invisible.

### AD-5 — L'API publique est un contrat read-model, pas la base exposée

- **Binds:** CAP-1, CAP-2, CAP-4, CAP-5, CAP-6
- **Prevents:** fuite de champs restreints, requêtes arbitraires coûteuses, couples frontend/base impossibles à faire évoluer.
- **Rule:** le frontend consomme uniquement des endpoints Next.js versionnés `/api/v1/*` adossés à des vues `public.*`; aucune clé service ou connexion SQL directe n'est accessible au navigateur. Les réponses listes sont paginées ou bornées; les erreurs utilisent l'enveloppe conventionnelle.

### AD-6 — Le cadastre de fond est externalisé; seules les parcelles liées sont servies par nous

- **Binds:** CAP-3, CAP-4, CAP-7
- **Prevents:** coût initial d'hébergement du cadastre France entier, duplication d'un flux volumineux avant validation produit, carte bloquée par des tuiles lourdes.
- **Rule:** le fond cadastral utilise le service de tuiles vectorielles DINUM/OpenMapTiles. Le pipeline ne stocke que les géométries des parcelles réellement liées; l'overlay est servi en MVT dynamique via PostGIS avec index spatial. La couche overlay conserve `idu`, `siren`, `commune_insee` et un identifiant de version de run. La carte conserve toujours les attributions requises OpenStreetMap/contributors, OpenMapTiles/DINUM et Cadastre.

### AD-7 — Les surfaces communales sont dédupliquées par parcelle

- **Binds:** CAP-2, CAP-3, CAP-5
- **Prevents:** double comptage quand plusieurs élus sont liés à une même SCI ou quand plusieurs sociétés liées détiennent des droits sur la même parcelle.
- **Rule:** les indicateurs publics de surface utilisent des vues dédupliquées par `parcel_id`/`idu`; les compteurs de relations peuvent compter les liens, mais jamais les surfaces sans déduplication.

### AD-8 — La rectification est une file isolée, pas une édition publique

- **Binds:** CAP-6
- **Prevents:** vandalisme ou correction directe des données publiées, mélange entre signalement et preuve source, mutation sans audit.
- **Rule:** le formulaire crée seulement une ligne `ops.rectification_requests` avec contexte, description et références optionnelles. Aucune donnée publiée ne change avant revue humaine puis nouveau `pipeline_run` ou correctif versionné. L'endpoint impose au minimum honeypot et rate limit par IP car le MVP n'a pas de comptes utilisateurs.

### AD-9 — Le pipeline est idempotent et rejouable par étape

- **Binds:** CAP-7
- **Prevents:** reprises impossibles après interruption, doublons en cas de relance, impossibilité de rejouer Auray sans relancer la France.
- **Rule:** chaque étape `extract`, `normalize`, `match`, `enrich`, `publish` est pure vis-à-vis de ses entrées versionnées et peut être relancée avec le même `pipeline_run_id` logique sans dupliquer les faits. Les clés naturelles (`code_insee`, `siren`, `idu`, identités normalisées) ont des contraintes d'unicité ou des index correspondants.

### AD-10 — L'accès base et les migrations ont un chemin unique

- **Binds:** CAP-1, CAP-2, CAP-3, CAP-4, CAP-5, CAP-6, CAP-7
- **Prevents:** deux stratégies web/base incompatibles, migrations manuelles non rejouables, dérive entre schéma attendu et code déployé.
- **Rule:** le web utilise `postgres` (postgres.js) avec requêtes SQL paramétrées vers les vues `public.*`; aucun ORM web au MVP. Les migrations sont gérées par Alembic en fichiers versionnés forward-only; web et pipeline vérifient la version de schéma attendue au démarrage.

### AD-11 — L'exploitation initiale reste dans l'UE et minimale [ASSUMPTION]

- **Binds:** all
- **Prevents:** dispersion SaaS avant connaissance du volume réel, hébergement hors UE, coût managé non validé.
- **Rule:** le MVP part sur des conteneurs Docker sur un VPS européen Scaleway ou OVH: Caddy + Next.js + worker/cron ETL + PostgreSQL/PostGIS. Supabase managé ou base PostgreSQL managée Scaleway/OVH peut remplacer la base conteneurisée si le budget et l'exploitation le justifient, sans changer les AD-1 à AD-10. La base est sauvegardée quotidiennement hors conteneur avec rétention initiale de 30 jours; le web expose un healthcheck et le pipeline écrit l'état de chaque run dans `pipeline_runs`.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Naming (entities, files, interfaces, events) | SQL en snake_case anglais (`elected_official`, `company`, `parcel`, `official_company_link`); routes web en français lisible mais slugs stables; étapes pipeline verbes anglais (`extract`, `normalize`, `match`, `enrich`, `publish`). |
| Data & formats (ids, dates, error shapes, envelopes) | `code_insee` texte 5 caractères, `siren` texte 9 chiffres, `idu` texte cadastral, dates ISO 8601 UTC; réponse erreur `{ error: { code, message, details? } }`; réponse liste `{ items, meta }`. |
| State & cross-cutting (mutation, errors, logging, config, auth) | mutation publiée uniquement par pipeline; logs structurés JSON avec `pipeline_run_id`; configuration par variables d'environnement; aucun secret dans le dépôt; pas d'authentification utilisateur au MVP. |
| Privacy | champs de naissance restreints en `staging`/`core`; `public` limite à `birth_year`; aucune donnée de contact de l'élu au-delà des sources publiques nécessaires. |
| Cache & performance | réponses liste/synthèse cache court côté serveur; tuiles overlay cache par `pipeline_run_id`; invalidation naturelle à chaque nouvelle publication. |

## Stack

| Name | Version |
| --- | --- |
| Node.js | 26.15.0 |
| Next.js | 16.5.2 |
| React | 19.3.1 |
| TypeScript | 7.0.2 |
| Tailwind CSS | 4.3.5 |
| MapLibre GL JS | 6.22.0 |
| Python | 3.14.11 |
| pandas | 3.1.2 |
| GeoPandas | 1.2.1 |
| SQLAlchemy | 2.1.10 |
| Alembic | 1.20.1 |
| PostgreSQL | 17.12 |
| PostGIS | 3.7.0 |
| postgres.js | 4.3.0 |
| Caddy | 2.11.9 |

## Structural Seed

```mermaid
flowchart LR
  Browser["Browser"] --> Caddy["Caddy"]
  Caddy --> Web["Next.js web"]
  Web --> DB["PostgreSQL/PostGIS"]
  Cron["cron/systemd timer"] --> Pipeline["Python ETL"]
  Pipeline --> DB
  Pipeline --> OpenData["RNE / INPI / DGFiP / Cadastre"]
  Web --> Tiles["DINUM cadastral tiles"]
```

```mermaid
erDiagram
  PIPELINE_RUN ||--o{ SOURCE_SNAPSHOT : captures
  COMMUNE ||--o{ ELECTED_OFFICIAL : mandates
  ELECTED_OFFICIAL ||--o{ OFFICIAL_COMPANY_LINK : has
  COMPANY ||--o{ OFFICIAL_COMPANY_LINK : linked_by
  COMPANY ||--o{ PROPERTY_RIGHT : holds
  PARCEL ||--o{ PROPERTY_RIGHT : concerned_by
  PIPELINE_RUN ||--o{ OFFICIAL_COMPANY_LINK : publishes
  PIPELINE_RUN ||--o{ PROPERTY_RIGHT : publishes
```

```text
/
  web/                  # Next.js app, routes publiques et API read-model
  pipelines/            # Python ETL CLI + étapes extract/normalize/match/enrich/publish
  db/
    migrations/         # migrations Alembic PostgreSQL/PostGIS
    views/              # vues public.* et contrats read-model
  infra/
    docker-compose.yml  # caddy, web, worker/cron ETL, postgres local ou externe
    caddy/              # configuration reverse proxy
  _bmad-output/         # artefacts BMAD, hors runtime
```

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| CAP-1 recherche commune | `web` + endpoint `/api/v1/communes/search` + vue `public.communes` | AD-1, AD-5, conventions erreurs/cache |
| CAP-2 synthèse communale | vues `public.commune_summary` + endpoint summary | AD-1, AD-4, AD-5, AD-7 |
| CAP-3 carte interactive | MapLibre, tuiles DINUM, endpoint MVT overlay | AD-1, AD-5, AD-6 |
| CAP-4 pop-up parcelle | endpoint parcelle liée + vues public parcel/property/company | AD-1, AD-3, AD-4, AD-5 |
| CAP-5 liste/fiches élus | endpoints officials/detail + vues public | AD-1, AD-3, AD-5, AD-7 |
| CAP-6 transparence méthodo | métadonnées de source dans API + pages statiques/rectification | AD-4, AD-5, AD-8 |
| CAP-7 pipeline batch | `pipelines` + schémas `staging/core/public` | AD-1, AD-2, AD-3, AD-4, AD-9, AD-10 |
| Exploitation | `infra` | AD-11 |

## Deferred

- **Supabase managé ou PostgreSQL managé Scaleway/OVH:** attendre budget mensuel acceptable, volume réel MAJIC/géométries liées et tolérance d'exploitation.
- **Miroir PMTiles cadastre France entier:** différé tant que le service DINUM couvre le besoin; revisiter si disponibilité, performance ou souveraineté runtime devient insuffisante.
- **Orchestrateur data (Dagster/Airflow):** différé; le MVP utilise une CLI idempotente + cron jusqu'à ce que la complexité de reprise/observabilité le justifie.
- **Back-office de revue des rectifications:** différé; la première version peut être traitée par requêtes internes tant que le volume est faible.
- **Exports CSV/PDF, DVF, GPU, holdings:** post-MVP selon le spec, non architecturés ici.
- **Cadence exacte:** mensuelle par défaut à confirmer après la première passe nationale et mesure compute.
- **Conservation et propriétaire de revue des rectifications:** à décider avant mise en production; la table peut contenir des données personnelles et ne doit pas hériter d'une rétention implicite.
- **Alerting externe:** différé après le premier déploiement; healthcheck web et état `pipeline_runs` sont le minimum obligatoire.
