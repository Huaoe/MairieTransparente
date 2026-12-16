---
title: 'Story 1.1 : Socle local reproductible'
type: 'feature'
created: '2026-12-16'
status: 'done'
baseline_commit: '8477050dd125162e453d55a629da687fd04b7bc3'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="intention métier réservée à l’utilisateur">

## Intent

**Problème :** Le dépôt ne contient encore aucun runtime commun aux stories du pilote.

**Approche :** Livrer un environnement local reproductible pour Next.js, le pipeline Python et PostgreSQL/PostGIS, avec migrations Alembic, contrôle de révision au démarrage et commandes vérifiables.

## Boundaries & Constraints

**Toujours :** respecter AD-1, AD-2, AD-9, AD-10 et AD-11 ; figer les versions utilisées selon l’architecture ; séparer les accès web, pipeline et migration ; garder les secrets hors Git et les migrations ascendantes dans `db/migrations`.

**Jamais :** ajouter de workflow GitHub automatique, ingérer ou publier des données métier dans cette story, créer des recherches, des fiches, une carte ou un déploiement de production.

## I/O & Edge-Case Matrix

| État | Action | Résultat attendu | Erreur |
|---|---|---|---|
| Dépôt propre, environnement documenté | Installer, démarrer Compose, migrer et construire | PostGIS et schémas `staging`, `core`, `public`, `ops` ; santé web OK | Un échec de migration empêche le démarrage du web |
| Aucune configuration de base | Invoquer `--help` | Les cinq étapes sont listées sans ouvrir de connexion | — |
| Révision absente, différente ou multiple ; base inaccessible | Démarrer le web ou exécuter une étape | Refus avec code non nul | Message sans chaîne de connexion |
| Service web déjà démarré, base devenue incompatible | Appeler la santé web | Indisponible | HTTP 503 sans détails SQL |

</frozen-after-approval>

## Code Map

- `_bmad-output/planning-artifacts/epics.md` — AC de la story 1.1 ; 1.2 et 1.3 ajoutent les premières données publiées.
- `_bmad-output/specs/spec-transparence-locale/donnees-et-pipeline.md` — contrats de provenance, de rejeu et de séparation des données.
- `README.md`, `.gitignore` — documentation et exclusion de l’environnement local. Le graphe graft ne contient pas d’applicatif à réutiliser.

## Tasks & Acceptance

**Exécution :**
- [x] `db/migrations/`, `db/schema-version` — créer la révision initiale, les frontières de schémas et le registre opérationnel des exécutions.
- [x] `pipelines/` — verrouiller les dépendances ; exposer les cinq commandes et vérifier la révision avant leur traitement.
- [x] `web/` — verrouiller les dépendances, initialiser App Router, l’accès SQL serveur et le point de santé dynamique.
- [x] `infra/docker-compose.yml`, `infra/caddy/`, `.env.example` — démarrer l’ensemble avec des identités distinctes et des mots de passe fournis localement.
- [x] `web/tests/`, `pipelines/tests/`, `README.md` — tester l’incompatibilité et documenter le parcours de vérification.

**Critère complémentaire :** Étant donné le dépôt initialisé, l’inspection ne doit trouver aucun secret versionné ; les fichiers de migration ne permettent aucune descente.

## Implementation Notes

- `db/schema-version` est partagé par les deux runtimes ; Alembic vérifie qu’il correspond à son unique tête. Le registre `ops.pipeline_runs` n’enregistre pas d’exécutions fictives tant que les traitements métier ne sont pas branchés.
- Next.js vérifie la révision dans les scripts `prestart` et `predev`, avant l’ouverture du port. Le hook d’instrumentation essayé pendant la mise au point signalait une erreur mais laissait le processus à l’écoute ; le test d’intégration de refus a détecté ce comportement.
- Gates locaux : Biome, TypeScript, 4 tests web, build Next.js, Ruff, mypy, 11 tests Python et démarrage Compose avec Alembic. Le script d’intégration a vérifié les quatre schémas, PostGIS 3.7.0 sur PostgreSQL 17.12, la révision `0001_socle`, la santé, l’aide et les deux refus (code 1). La descente Alembic échoue comme attendu.

## Spec Change Log

- 2026-12-16 — Contexte, cartographie et implémentation effectués dans la session, sans sous-agent ; graphe initial consulté via `graft build` et `graft ask`. Passage des points de contrôle sans interruption, conformément à la consigne de cette lane.
- 2026-12-16 — Trois angles de revue exécutés successivement dans la session, sans sous-agent : recherche à l’aveugle, parcours des cas limites, lacunes de vérification. Pour le premier angle : min(⌊√222,9 + 1⌋, 10) = 10 pistes. Le refus du démarrage et le contrôle de santé emploient la même vérification de révision ; conserver ces deux points de contrôle.

## Review Triage Log

| Angle · piste | Verdict | Éléments vérifiés et décision |
|---|---|---|
| Aveugle · démarrage avant validation | faux | `prestart` bloque le processus avant `next start` (code 1 dans le test Compose) ; `predev` refuse aussi une URI absente. Lancer Next.js directement n’est pas le point d’entrée documenté. |
| Aveugle · accès du web aux données privées | faux | Les tests SQL de privilèges ont renvoyé `t\|t\|t` : pas d’accès web aux trois schémas internes, révision accessible en lecture seule et insertion du suivi possible pour l’ETL. |
| Aveugle · descente Alembic | faux | La commande `downgrade base` sur le volume de test a renvoyé `NotImplementedError` et n’a pas changé la révision. |
| Aveugle · secrets dans les exemples | faux | Les trois champs du gabarit sont vides ; `git check-ignore` confirme l’exclusion des fichiers d’environnement locaux. |
| Aveugle · version PostGIS non maîtrisée | faux | Le digest est fixé et le contrôle local a mesuré PostgreSQL 17.12 / PostGIS 3.7.0. |
| Aveugle · aucune localisation des commandes | faible | Python traduit les descriptions des étapes mais argparse conserve son libellé d’aide standard en anglais ; sans incidence sur les commandes ou le guide. |
| Aveugle · pas d’image PostGIS ARM native | faible | Le manifeste publié n’expose qu’amd64. Le README décrit l’émulation ; la vérification a été faite sur amd64. |
| Aveugle · installation Python hors dépôt | faible | Le verrou et `uv sync --locked` installent le projet en mode éditable, avec le fichier de version à la racine. La distribution d’un paquet autonome n’est pas dans cette story. |
| Aveugle · image pipeline partagée sur le poste | faible | Le tag local est commun aux projets Compose ; chaque démarrage documenté reconstruit l’image de son checkout. Les volumes et les réseaux restent isolés par projet. |
| Aveugle · aucun enregistrement pour les étapes vides | faux | La CLI refuse explicitement ces étapes ; aucun traitement métier ni run n’a lieu. Le premier traitement réel devra renseigner le registre. |
| Cas limites · version absente, différente ou multiple | faux | Les deux validations exigent exactement la valeur attendue ; tests unitaires et scénario sur base incompatible exécutés. |
| Cas limites · fuite des détails d’échec | faux | Les deux gardes remplacent les erreurs de connexion ; le JSON 503 ne contient pas de détail de requête ou de connexion. |
| Vérification · câblage HTTP du 503 uniquement simulé | faible | Le test unitaire cible le gestionnaire. En complément, le service déjà démarré a effectivement renvoyé HTTP 503 et `SERVICE_UNAVAILABLE` pendant un changement de révision contrôlé sur la base de test. |

## Verification

- Web : `npm ci`, puis `npm run lint`, `npm run typecheck`, `npm test` et `npm run build` dans `web/`.
- Python : `uv sync --locked`, puis Ruff, mypy, pytest et `mairie-pipeline --help` dans `pipelines/`.
- Intégration : suivre le parcours Compose du README, vérifier les quatre schémas et PostGIS, appeler la santé puis vérifier les deux refus sur une base vide.
