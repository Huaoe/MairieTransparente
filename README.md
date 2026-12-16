# MairieTransparente

Plateforme citoyenne de transparence locale visant à cartographier les liens publics entre élus municipaux, sociétés/SCI et biens immobiliers détenus par des personnes morales.

> État actuel : **socle local et recherche de commune disponibles** après import du référentiel. La synthèse communale et les traitements métier associés restent à implémenter.

## Vision

Les données sur les mandats privés et le patrimoine immobilier sociétaire des élus sont publiques, mais dispersées dans plusieurs bases administratives. MairieTransparente les consolide dans une interface web cartographique pour aider citoyens, journalistes, associations et élus d'opposition à comprendre les relations économiques locales sans conclure automatiquement à un conflit d'intérêts.

Commune pilote : **Auray (56007)**.  
Couverture cible MVP : **France métropolitaine + DROM**.

## MVP visé

- Recherche de commune par nom ou code postal.
- Synthèse communale : élus, élus avec mandat privé, sociétés liées, surface foncière dédupliquée.
- Carte interactive des parcelles et locaux détenus par des sociétés liées aux élus.
- Filtres par élu, forme juridique et périmètre géographique.
- Fiches élus avec sociétés, rôles, biens et navigation vers la carte.
- Transparence méthodologique permanente : limites des données, dates des sources, droit de rectification.

## Limites explicites du MVP

- Données issues uniquement de sources Open Data officielles.
- Biens couverts uniquement lorsqu'ils sont détenus via des personnes morales, hors EURL/SASU.
- Aucun bien en nom propre.
- Aucun verdict automatisé de conflit d'intérêts.
- Pas de DVF, zonage GPU, chaînes de holdings ni export CSV/PDF dans le MVP.
- Jour exact de naissance jamais affiché publiquement.

## Artefacts BMAD

| Artefact | Rôle |
|---|---|
| [`_bmad-output/planning-artifacts/prd-transparence-locale.md`](./_bmad-output/planning-artifacts/prd-transparence-locale.md) | PRD source fourni pour le cadrage |
| [`_bmad-output/specs/spec-transparence-locale/SPEC.md`](./_bmad-output/specs/spec-transparence-locale/SPEC.md) | Contrat canonique BMAD : why, capabilities, constraints, non-goals, success signal |
| [`_bmad-output/specs/spec-transparence-locale/donnees-et-pipeline.md`](./_bmad-output/specs/spec-transparence-locale/donnees-et-pipeline.md) | Sources Open Data, ETL, règles de croisement et déduplication |
| [`_bmad-output/specs/spec-transparence-locale/parcours-et-personas.md`](./_bmad-output/specs/spec-transparence-locale/parcours-et-personas.md) | Personas et parcours utilisateur MVP |
| [`_bmad-output/specs/spec-transparence-locale/conformite-rgpd.md`](./_bmad-output/specs/spec-transparence-locale/conformite-rgpd.md) | RGPD, limites légales, rectification et garde-fous produit |
| [`_bmad-output/specs/spec-transparence-locale/evolutions-post-mvp.md`](./_bmad-output/specs/spec-transparence-locale/evolutions-post-mvp.md) | V2+ : DVF, GPU, holdings, exports |
| [`_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md`](./_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md) | Direction visuelle UX validée |
| [`_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md`](./_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md) | Architecture d'information, comportements, états et parcours validés |
| [`_bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md`](./_bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md) | Spine technique final : invariants, décisions d'architecture, stack et seed structurel |
| [`_bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-EXPLIQUEE.md`](./_bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-EXPLIQUEE.md) | Synthèse lisible de l'architecture pour décideur et équipe |
| [`_bmad-output/planning-artifacts/epics.md`](./_bmad-output/planning-artifacts/epics.md) | Découpage validé en 5 epics et 26 stories avec critères d'acceptation |
| [`_bmad-output/planning-artifacts/prd-v2-radar-ethique.md`](./_bmad-output/planning-artifacts/prd-v2-radar-ethique.md) | PRD V2 consigné pour le cycle post-MVP, hors périmètre V1 |

## Processus BMAD préparé

1. **Spécification — initialisée** : transformer le PRD en `SPEC.md` + compagnons.
2. **Élicitation — non retenue pour l'instant** : Thomas a choisi de garder le cadrage initial ; elle reste disponible pour challenger les questions ouvertes.
3. **UX — validée** : `DESIGN.md` et `EXPERIENCE.md` sont `status: final`.
4. **Architecture — finalisée** : `ARCHITECTURE-SPINE.md` est `status: final` et accompagnée d'une synthèse lisible.
5. **Épics et stories — finalisés** : `epics.md` contient 5 epics et 26 stories validées avec couverture FR/UX/architecture.
6. **Sprint planning — prochaine étape** : utiliser `bmad-sprint-planning` pour ordonner les stories et initialiser le statut sprint.
7. **Build** : utiliser `bmad-build` ou `bmad-build-auto`, en passant systématiquement par `graft` conformément à [`AGENTS.md`](./AGENTS.md).
8. **Revue** : utiliser `bmad-code-review` puis `bmad-retrospective` après chaque epic ou release.

## Questions ouvertes à trancher

- Vérifier l'accès INPI/SFTP et les champs dirigeants réellement disponibles pour le matching strict à l'échelle nationale.
- Choisir le budget/provider exact : VPS simple, base managée européenne ou Supabase.
- Choisir la cadence de rafraîchissement MVP après mesure de la première passe nationale : mensuelle ou trimestrielle.
- Définir le périmètre élargi : EPCI, département, ou les deux.
- Nommer le propriétaire humain et la durée de conservation des demandes de rectification avant production.

## Stack cible retenue

- **Frontend/API :** Next.js, React, TypeScript, Tailwind CSS, MapLibre GL JS.
- **Backend/data :** Python, pandas, GeoPandas, SQLAlchemy, Alembic.
- **Base :** PostgreSQL + PostGIS, accès web via postgres.js.
- **Carte :** fond cadastral DINUM/OpenMapTiles + overlay MVT PostGIS des seules parcelles liées.
- **Hébergement initial [ASSUMPTION] :** conteneurs Docker sur VPS européen Scaleway ou OVH.

## Démarrage local

Prérequis : Docker avec Compose v2. L’image PostGIS épinglée pour ce socle est publiée pour Linux amd64 ; sur un hôte ARM, activer l’émulation amd64 et définir `DOCKER_DEFAULT_PLATFORM=linux/amd64`. Node.js, Python et les dépendances sont installés dans les images.

Depuis la racine du dépôt :

```bash
cp .env.example .env
# Renseigner les trois mots de passe dans .env, chacun généré par : openssl rand -hex 32
docker compose --env-file .env -f infra/docker-compose.yml up --build --wait
curl --fail --show-error http://127.0.0.1:3000/api/health
docker compose --env-file .env -f infra/docker-compose.yml run --rm pipeline mairie-pipeline --help
```

Compose attend PostgreSQL, exécute `alembic upgrade head`, puis démarre Next.js et Caddy. La santé renvoie `{"status":"ok"}`. Le port est configurable par `WEB_PORT` (par défaut 3000). Seul Caddy est exposé sur la boucle locale ; la base n’est pas publiée sur l’hôte.

Pour isoler les conteneurs, le volume de base de données et le port HTTP, définir un `COMPOSE_PROJECT_NAME` et un `WEB_PORT` distincts dans le `.env` de chaque copie du dépôt (clone ou worktree).

Les rôles `mairie_migration`, `mairie_pipeline` et `mairie_web` ont des mots de passe distincts. Générer des valeurs hexadécimales (elles sont intégrées aux URI sans échappement). Les mots de passe sont lus à l’initialisation du volume PostgreSQL ; modifier ensuite `.env` ne les renouvelle pas dans la base. Ne pas versionner `.env`. Pour un lancement hors Compose, fournir à chaque processus uniquement son URI : `MIGRATION_DATABASE_URL` et `PIPELINE_DATABASE_URL` au format `postgresql+psycopg://…`, `WEB_DATABASE_URL` au format `postgresql://…`. L’aide de la CLI et la compilation web ne nécessitent pas de connexion.

Démarrer le web avec `npm run dev` ou `npm start` depuis `web/` : leurs précommandes vérifient la révision avant que Next.js n’écoute sur le port.

### Import du référentiel communal

Depuis la racine du dépôt et avec la pile démarrée :

```bash
# Télécharger et importer en batch le référentiel officiel de geo.api.gouv.fr.
docker compose --env-file .env -f infra/docker-compose.yml run --rm pipeline mairie-pipeline extract communes

# Ou rejouer le petit échantillon embarqué, sans accès Internet (base locale de test).
docker compose --env-file .env -f infra/docker-compose.yml run --rm pipeline mairie-pipeline extract communes --input tests/fixtures/communes.json

# Vérifier les suggestions : Auray (56007), 56400, département 56.
curl --fail --get --data-urlencode 'q=56400' http://127.0.0.1:3000/api/v1/communes/search
```

L’import conserve l’export brut, son empreinte SHA-256 et son identifiant d’exécution. Une extraction officielle enregistre l’URL et la date de collecte. Un rejeu local est identifié comme tel, sans exposer le chemin du fichier ni attribuer une date d’extraction inconnue ; l’heure du rejeu figure dans le registre des exécutions. Les communes sont insérées ou mises à jour par code INSEE ; un rejeu ne crée pas de doublons et n’efface pas les lignes absentes d’un export partiel. Les suggestions sont limitées à dix : nom exact en premier, puis population décroissante pour départager les correspondances. Le navigateur ne consulte que l’API du site.

## Gates locaux

Les commandes suivantes supposent la pile démarrée. Définir l’alias shell, puis lancer chaque contrôle :

```bash
alias mairie-compose='docker compose --env-file .env -f infra/docker-compose.yml'
mairie-compose run --rm --no-deps web npm run lint
mairie-compose run --rm --no-deps web npm run typecheck
mairie-compose run --rm --no-deps web npm test
# La construction de l’image web exécute déjà npm run build.
mairie-compose run --rm --no-deps pipeline ruff check --config pyproject.toml . ../db/migrations
mairie-compose run --rm --no-deps pipeline mypy src tests ../db/migrations
mairie-compose exec -T db psql -v ON_ERROR_STOP=1 -U mairie_migration -d postgres \
  -c 'CREATE DATABASE mairie_rne_tests'
mairie-compose run --rm --no-deps migrate sh -ec '
  export MIGRATION_DATABASE_URL="${MIGRATION_DATABASE_URL%/*}/mairie_rne_tests"
  exec alembic -c ../db/migrations/alembic.ini upgrade head
'
mairie-compose run --rm --no-deps pipeline sh -ec '
  export RNE_TEST_DATABASE_URL="${PIPELINE_DATABASE_URL%/*}/mairie_rne_tests"
  exec pytest
'
bash infra/check-local.sh --env-file .env
```

Créer la base dédiée `mairie_rne_tests` une fois par pile locale : pytest y publie la fixture et ne touche pas à la base de travail. Le script vérifie les quatre schémas, les versions PostgreSQL/PostGIS, la santé, l’aide de la CLI et le refus des deux runtimes sur une autre base temporaire à révision incompatible.

Sans conteneur, installer les outils dans les versions de `web/.node-version` et `pipelines/.python-version`, puis utiliser `npm ci` depuis `web/` et `uv sync --locked` depuis `pipelines/`. Exécuter les commandes npm dans `web/` et celles de Python avec `uv run --locked` dans `pipelines/`. Pour appliquer le schéma, exécuter depuis `pipelines/` :

```bash
uv run --locked alembic -c ../db/migrations/alembic.ini upgrade head
```

## Contrat de données pour les stories suivantes

- Ajouter des migrations ascendantes dans `db/migrations/versions/` ; ne jamais modifier une migration appliquée. Mettre à jour `db/schema-version` dans le même changement. Alembic impose une seule tête ; les deux runtimes refusent les révisions absentes, différentes ou multiples.
- Le rôle web ne peut lire que le modèle `public` (et sa métadonnée de révision), sans accès aux objets `staging`, `core` ou `ops`. Pour la recherche, exposer `public.communes` par `/api/v1/communes/search` ; requêtes SQL paramétrées côté serveur via `web/lib/schema.ts`.
- Pour le rapprochement strict (1.4), lire `core.elected_official` pour le run ciblé : `last_name_normalized`, `first_name_normalized`, `birth_month` et `birth_year`. La normalisation replie la casse, retire les accents et réduit les espaces, sans retirer les tirets. Un mois ou une année absent interdit le rapprochement strict. L’UUID de l’élu est stable lors du rejeu du même run, pas entre deux instantanés différents.
- Pour l’enrichissement MAJIC (1.5), consommer les liens acceptés via `public.official_company_links` (ou `core.official_company_link` pour le run publié actif dans `core.match_publication`) en joignant sur `siren` exact (9 chiffres, indexé). Chaque lien porte `official_id`, `siren`, `role`, `started_on`, `matching_rule_version`, `pipeline_run_id`, `source_key` et `source_extracted_at`.
- Pour la synthèse (1.6), compter `public.elected_officials` avec `code_insee = '56007'` pour le total d’élus, `COUNT(DISTINCT official_id)` dans `public.official_company_links` pour les élus ayant au moins un mandat privé, et `COUNT(DISTINCT siren)` pour les sociétés liées. Joindre `public.elected_mandates.official_id` à `public.elected_officials.id` pour les mandats municipaux (distincts des mandats privés). Les vues publiques n’exposent aucun champ de naissance ni aucun candidat incertain (`core.match_audit` reste interne).
- Pour l’extracteur national dirigeants (5.1), implémenter le protocole `OfficerSource` (`pipelines/src/mairie_pipeline/officers.py`) : propriété `source_key -> str` et méthode `extract(code_insee: str) -> OfficerExtract` renvoyant `code_insee`, `source_key`, `source_url`, `source_sha256` et `raw_rows` (dictionnaires de candidats avec `siren`, `denomination`, `role`, `last_name`, `first_name`, `birth_month`/`birth_year` ou `date_de_naissance` au format `AAAA-MM`, et en option `legal_form`, `naf_code`, `status`, `started_on`, `person_type`). Le moteur `matching.py` reste inchangé.
- Pour la carte et les fiches, lire `public.property_rights` et `public.majic_parcels`. Relier un droit aux élus via `public.official_company_links` par `(match_run_id, siren)` côté MAJIC et `(pipeline_run_id, siren)` côté liens. La vue des parcelles contient une ligne par IDU et par commune publiée.

## Rapprochement strict élu-dirigeant d’Auray

Après publication d’un run RNE (ci-dessous), extraire les candidats dirigeants, lancer le rapprochement strict puis publier les liens acceptés :

```bash
mairie-compose run --rm --no-deps pipeline mairie-pipeline extract dirigeants
read -r OFFICER_RUN_ID  # Coller l’UUID pipeline_run_id renvoyé par extract dirigeants.
mairie-compose run --rm --no-deps pipeline mairie-pipeline match --run-id "$OFFICER_RUN_ID"
read -r MATCH_RUN_ID    # Coller l’UUID pipeline_run_id renvoyé par match.
mairie-compose run --rm --no-deps pipeline mairie-pipeline publish --run-id "$MATCH_RUN_ID"
```

Par défaut, `extract dirigeants` utilise la fixture versionnée `pipelines/fixtures/auray_company_officers.json` (passer `--input <fichier.json>` pour rejouer un autre export). `match` cible automatiquement le run RNE publié actif pour la commune (ou `--rne-run-id <uuid>`). Seules les concordances exactes sur `(last_name_normalized, first_name_normalized, birth_month, birth_year)` créent un lien dans `core.official_company_link` avec la version de règle `strict-name-first-birth-ym-v1` ; les homonymes à mois/année distincts et les candidats sans mois ou année de naissance sont consignés uniquement dans `core.match_audit` (inaccessible au rôle `mairie_web`).

L’extracteur INPI officiel est prévu en Story 5.1. Un résultat obtenu avec les dirigeants synthétiques ne mesure pas les mandats privés réels d’Auray, même si le RNE et la DGFiP utilisés sont officiels. Réserver les témoins positifs à une base de test isolée : les sources synthétiques INPI et MAJIC y sont étiquetées `fixture_…` et affichées comme jeux de test.

## Enrichissement MAJIC d’Auray

Après publication du rapprochement, lancer :

```bash
mairie-compose run --rm --no-deps pipeline mairie-pipeline enrich
read -r MAJIC_RUN_ID  # Coller l’UUID pipeline_run_id renvoyé par enrich.
mairie-compose run --rm --no-deps pipeline mairie-pipeline publish --run-id "$MAJIC_RUN_ID"
curl --fail http://127.0.0.1:3000/api/v1/communes/56007/summary
```

La source est le [jeu ouvert de la DGFiP](https://www.data.gouv.fr/datasets/fichiers-des-locaux-et-des-parcelles-des-personnes-morales/), situation au **1er janvier 2026** : archive [parcelles 31 à 60](https://data.economie.gouv.fr/api/v2/catalog/datasets/fichiers-des-locaux-et-des-parcelles-des-personnes-morales/attachments/fichier_des_parcelles_31_a_60_situation_2026zip?download=1) et archive [locaux](https://data.economie.gouv.fr/api/v2/catalog/datasets/fichiers-des-locaux-et-des-parcelles-des-personnes-morales/attachments/fichiers_des_locaux_situation_2026zip?download=1). Le pipeline vérifie les deux empreintes d’archive, lit seulement `PM_26_NB_560.csv` et `PM_26_B_560.csv`, puis conserve les lignes brutes d’Auray. `enrich --archives PARCELLES.zip LOCAUX.zip` (fichiers à monter dans le conteneur) rejoue ces mêmes archives vérifiées sans réseau. Un rejeu du même contenu communal dans un autre ordre retrouve le même run pour le même rapprochement actif.

Les droits ne sortent du modèle interne qu’avec un SIREN exact de neuf chiffres et un lien accepté. La synthèse additionne la **contenance cadastrale connue une fois par IDU**, même si plusieurs sociétés, élus, droits ou subdivisions concernent la parcelle. Seule la contenance totale de la parcelle est retenue ; ni les surfaces des subdivisions fiscales ni une estimation de la surface des locaux ne sont ajoutées. Un droit enregistré ne désigne pas nécessairement un propriétaire.

La contenance ne compte que si un droit sur la parcelle elle-même est rattaché à un lien accepté. Un droit sur un local seul conserve sa référence parcellaire, mais ne contribue pas au total, même si la contenance de la parcelle est connue.

Le nouvel enrichissement est invisible jusqu’à `publish`. Si la publication RNE ou matching change, un enrichissement incompatible devient indisponible. La synthèse renvoie `null` si une publication compatible manque et zéro si une source a été publiée mais ne donne aucun lien ou aucune surface identifiée. Les métadonnées DGFiP distinguent le millésime (`source_date`) de la collecte (`source_extracted_at`).

Pour un contrôle positif de bout en bout, utiliser **une autre base locale** : importer le référentiel, publier le RNE de `tests/rne-auray.csv` et les dirigeants synthétiques, puis lancer `enrich --fixture tests/fixtures/majic-parcelles-56.csv tests/fixtures/majic-locaux-56.csv` et publier. La fixture utilise les mêmes en-têtes que les fichiers DGFiP ; ses adresses et surfaces ne sont pas des preuves réelles.

## Import RNE d’Auray

Sur la pile locale démarrée, utiliser l’alias `mairie-compose` ci-dessus :

```bash
mairie-compose run --rm --no-deps pipeline mairie-pipeline extract
read -r RUN_ID  # Coller l’UUID pipeline_run_id renvoyé par extract.
mairie-compose run --rm --no-deps pipeline mairie-pipeline normalize --run-id "$RUN_ID"
mairie-compose run --rm --no-deps pipeline mairie-pipeline publish --run-id "$RUN_ID"
```

`extract` télécharge le [CSV national des conseillers municipaux](https://www.data.gouv.fr/api/1/datasets/r/d5f400de-ae3f-4966-8cb6-a85c70c6c24a) et ne conserve que les lignes brutes d’Auray dans `staging.rne_snapshot`, avec l’URL résolue, la date d’extraction et l’empreinte du fichier. `extract --source-file tests/rne-auray.csv` utilise la fixture synthétique embarquée. Les mêmes octets pour la même source et commune retrouvent le même run ; de nouveaux octets préparent un nouveau run sans modifier les vues avant `publish`. La publication explicite d’un run normalisé antérieur restaure son instantané.

Pour le test PostgreSQL de rejeu dans pytest, fournir `RNE_TEST_DATABASE_URL` avec le rôle pipeline sur une base **de test dédiée et migrée** : le test publie sa fixture pour Auray.

Arrêter l’environnement sans effacer les données : `docker compose --env-file .env -f infra/docker-compose.yml down`. Pour la production, le stockage, les sauvegardes hors conteneur et le déploiement en UE restent à configurer.
