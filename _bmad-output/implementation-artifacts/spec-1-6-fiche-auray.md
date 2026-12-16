---
title: 'Story 1.6 — Fiche Auray avec synthèse et méthode'
type: 'feature'
created: '2026-12-16'
status: 'done'
baseline_commit: '23ba8fe112ca0b82fd8b74f6cd1c3829ade640e2'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="intention validée par le demandeur">

## Intent

La recherche ouvre une fiche sans synthèse. Afficher quatre indicateurs, leurs sources datées et les limites de leur interprétation, à partir d'un seul modèle de lecture public.

## Boundaries & Constraints

**Toujours :** ton neutre, bandeau permanent (biens en nom propre et EURL/SASU hors périmètre), lien « Méthode » par indicateur, navigation clavier et responsive selon DESIGN/EXPERIENCE. Réserver la carte, le panneau élus et les filtres fonctionnels à l'épopée 2 ; préparer leurs primitives visuelles.

**Jamais :** zéro fictif, candidats incertains, données personnelles dans la lignée, connexion SQL du navigateur ou détails internes dans les erreurs. Fixtures synthétiques hors runtime de production.

## I/O & Edge-Case Matrix

| Entrée / état | Résultat attendu |
|---|---|
| Commune publiée | `GET /api/v1/communes/56007/summary` : 200 `{ data: { code_insee, name, total_officials, officials_with_private_mandate, linked_companies_count, deduplicated_surface_m2 }, meta: { sources: { rne, inpi, dgfip } } }` ; chaque source est nulle ou contient `source_key`, `source_extracted_at` ISO 8601 UTC et `pipeline_run_id`. Cache serveur court. |
| Code invalide, commune inconnue, lecture indisponible | Respectivement 400, 404, 503 ; `{ error: { code, message } }` sans détails internes ni mise en cache de l'erreur. |
| Source non publiée | Valeurs inconnues à `null`, présentées comme « Non disponible ». Les valeurs et dates disponibles restent visibles. |
| Publication sans lien | Zéros publiés conservés ; « Aucun lien élu–société–parcelle n’a été identifié dans les sources actuelles. Cela ne signifie pas absence de patrimoine. » Lien vers la méthode. |
| Chargement ou échec de synthèse | Squelettes puis message neutre et bouton « Réessayer » relançant uniquement la synthèse. En-tête, bandeau et méthode restent accessibles. |

</frozen-after-approval>

## Code Map

- `db/migrations/versions/0003_elus_rne.py` : vues publiques et lignée RNE ; cette révision est déjà sur `origin/main`.
- `web/lib/schema.ts` : client PostgreSQL partagé et garde de révision. `web/lib/communes.ts` : convention d'erreur et cache court.
- `web/app/commune/[code_insee]/page.tsx` : en-tête existant indépendant de la synthèse. `web/app/globals.css` : tokens existants à préserver.

## Tasks & Acceptance

- [x] `db/migrations/versions/0006_commune_summary.py`, `db/schema-version` : vue par commune, chaînée sur `0003_elus_rne`, ascendante seulement. Rechaîner si nécessaire à l'intégration.
- [x] `web/lib/commune-summary.ts`, `web/app/api/v1/communes/[code_insee]/summary/route.ts` : lecture paramétrée de la vue, validation, typage et enveloppe.
- [x] `web/app/commune/[code_insee]/`, `web/app/methodologie/`, `web/app/globals.css` : charger la synthèse par l'API sans bloquer le reste. Appliquer Public Sans, valeurs tabulaires, cartes, bandeau ambre, liens info et primitives de filtres.
- [x] `web/tests/` : fixtures chargée, vide, incomplète et échec/reprise ; couvrir l'enveloppe et la distinction zéro/null dans la suite existante.
- [x] `_bmad-output/implementation-artifacts/sprint-status.yaml` : passer la 1.6 à `review` après vérification et revue.

**Acceptation :** étant donné une publication complète, l'ouverture de la fiche présente quatre indicateurs, trois dates lisibles et les liens de méthode sans vocabulaire accusatoire.

## Implementation Notes

- La police Public Sans est servie par l'application ; le build ne contacte aucun fournisseur de polices.
- La fiche conserve la lecture du référentiel communal pour le titre. Seule la synthèse lit `commune_summary`, via l'API dédiée.

## Spec Change Log

- 2026-12-16 — Trois lectures menées en session, sans sous-agent : revue à l’aveugle (six pistes sur 33,3 ko de diff), traçage des cas limites, vérification des preuves. Correctifs directs : lien INPI vers la notice officielle accessible et dépendance de l'effet de reprise sur l'état de chargement. Les distinctions zéro/null, la liste fermée de métadonnées et l'indépendance du bandeau sont conservées.

## Review Triage Log

| Lecture | Piste et décision |
|---|---|
| À l’aveugle | **Corrigé** — la page d'accueil DATA INPI a répondu 403 ici ; la notice RNE de l'INPI a répondu 200. |
| À l’aveugle | **Écarté** — le total ne compte pas les fonctions : la vue agrège les personnes de `elected_officials`, pas leurs lignes de mandat. |
| À l’aveugle | **Écarté** — la lignée ne publie pas de données d'identité ; le SQL et la sérialisation sélectionnent uniquement les trois champs du contrat. |
| À l’aveugle | **Écarté** — la fiche n'utilise pas une police distante : Fontsource fournit les fichiers au build. |
| À l’aveugle | **Hors périmètre** — les filtres interactifs dépendent de la carte et de la liste de l'épopée 2 ; seuls les styles sont livrés ici. |
| À l’aveugle | **Écarté** — aucun remplacement du référentiel n'est nécessaire pour traiter une panne de synthèse : la navigation et la méthode sont rendues séparément. |
| Cas limites | **Corrigé** — le lint a refusé le compteur dans les dépendances de l'effet ; la transition vers le chargement déclenche désormais la reprise, avec annulation à la sortie. |
| Cas limites | **Écarté** — absence de version RNE et absence de liens identifiés ne se confondent pas : les valeurs nulles ne déclenchent pas la notice de résultat vide, à la différence du zéro publié. |
| Vérification | **Comblé par contrôle local** — les tests unitaires n'exercent pas le SQL de production. Vérification de l'API via Compose avant et après publication RNE avec le rôle web : trois élus distincts, identifiant de run et date UTC, valeurs INPI/DGFiP nulles. |
| Vérification | **Comblé par contrôle local** — le test de reprise couvre la requête, pas le bouton. Contrôle Chromium avec interception de l'API : squelette, quatre cartes et trois dates, résultat vide, puis réponse 503 et reprise au clic sans recharger. |

## Design Notes

`public.commune_summary` projette les six champs de `data` et trois colonnes JSONB `rne`, `inpi`, `dgfip` du contrat. La 1.3 fournit `total_officials` et `rne` depuis les élus publiés ; sans publication, les deux restent nuls. La 1.4 doit remplir `officials_with_private_mandate` et `linked_companies_count` par identifiants d'élus et SIREN distincts, ainsi que `inpi`. La 1.5 doit remplir `deduplicated_surface_m2` (m², une surface par IDU) et `dgfip`. Ces cinq colonnes restent nulles tant que leurs publications n'existent pas.

## Verification

- Web : `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`.
- Pipelines : `uv run ruff check`, `uv run mypy src tests`, `uv run pytest`.
- Intégration : démarrage Compose avec migrations ; `infra/check-local.sh` ; capture PNG de `/commune/56007` en états chargé, vide et erreur partielle.

Résultats : quatre portes web réussies (12 tests), Ruff et mypy sans erreur, 27 tests Python sur le service PostgreSQL de test migré. Compose applique `0006_commune_summary` ; `bash infra/check-local.sh -p fiche-auray` confirme la santé web et les deux refus de révision incompatible. Trois captures Chromium vérifiées ; les chiffres complets et les zéros proviennent de fixtures, pas des données publiques.
