---
title: "Liens élu-dirigeant stricts"
type: feature
created: '2026-12-16'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: 23ba8fe112ca0b82fd8b74f6cd1c3829ade640e2
context:
  - _bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md
  - _bmad-output/specs/spec-transparence-locale/donnees-et-pipeline.md
  - _bmad-output/specs/spec-transparence-locale/conformite-rgpd.md
---

<frozen-after-approval reason="intention validée par le brief de la lane 1.4">

## Intent

Rapprocher les élus normalisés d’Auray (56007) et des candidats dirigeants d’entreprises extraits en batch selon une règle strictement exacte, afin qu’aucun homonyme ou candidat à naissance incomplète ne soit publié comme lien avéré.

En l’absence d’accès bulk INPI (story 5.1), l’extracteur repose sur une interface de source propre (`OfficerSource`) fournie avec une source sur fixture versionnée pour Auray (incluant correspondance stricte, homonyme à mois de naissance différent et candidat sans mois ou année de naissance). L’étape `match` produit `core.official_company_link` (avec `siren`, provenance et version de règle) et consigne les rejets incertains uniquement dans l’audit interne `core.match_audit`.

## Boundaries & Constraints

**Toujours :** réutiliser `rne.normalize_name` (casse, accents, espaces réduits, tirets conservés) pour normaliser les candidats ; exiger la concordance exacte des quatre champs (`last_name_normalized`, `first_name_normalized`, `birth_month`, `birth_year`) ; cibler par défaut le run RNE publié actif (`core.rne_publication`) ; stocker chaque lien accepté avec `siren` (9 chiffres), `matching_rule_version`, `pipeline_run_id`, `source_key` et `source_extracted_at` ; écrire les candidats incertains uniquement dans `core.match_audit` ; garantir l’idempotence des étapes `extract`, `match` et `publish`.

**Jamais :** aucun rapprochement probabiliste ni sur nom/prénom seuls ; aucune exposition publique des candidats incertains ni d’aucun champ de naissance (`birth_date`, `birth_month`, `birth_year`) dans `public.official_company_links` ; aucun appel live INPI depuis le web ; aucun workflow GitHub Actions ; ne pas implémenter MAJIC (1.5), la synthèse web (1.6) ou le canal bulk national INPI (5.1).

## I/O & Edge-Case Matrix

| Situation | Entrée | Résultat | Erreur / Audit |
|---|---|---|---|
| Correspondance stricte | Candidat personne physique au SIREN 9 chiffres, nom/prénom normalisés, mois et année identiques à un seul élu du run RNE ciblé | `core.company` upsertée, `core.official_company_link` créée avec provenance et `matching_rule_version`, exposée dans `public.official_company_links` après `publish` | N/A |
| Homonyme (mois ou année différent) | Deux personnes aux mêmes nom et prénom normalisés mais mois/année de naissance distincts | Aucun lien créé pour le candidat discordant ; aucun changement public | Ligne dans `core.match_audit` (`birth_month_mismatch` / `birth_year_mismatch` / `birth_date_mismatch`), invisible sous `mairie_web` |
| Naissance incomplète côté entreprise | Candidat sans mois, sans année, ou date masquée (`[PROTÉGÉ]`, `YYYY` seul) | Rejeté comme incertain, jamais rapproché | Ligne dans `core.match_audit` (`missing_birth_month` / `missing_birth_year` / `missing_birth_date`) |
| Élu sans naissance ou identité RNE ambiguë | Candidat correspondant par nom à un élu sans `birth_month`/`birth_year`, ou à plusieurs élus partageant les 4 champs | Aucun lien créé | Ligne dans `core.match_audit` (`official_missing_birth_date` / `ambiguous_official_identity`) |
| Rejeu | Mêmes octets dirigeants et même run RNE | Mêmes `pipeline_run_id`, zéro doublon en `staging`, `core` ou `public` | N/A |
| Entrée invalide ou run absent | JSON mal formé, SIREN invalide, run RNE non publié ou run dirigeants inconnu | Échec explicite sans donnée personnelle dans stderr, aucune publication modifiée | Code retour 1 |

</frozen-after-approval>

## Code Map

- `db/migrations/versions/0003_elus_rne.py` : schéma RNE (`staging.rne_snapshot`, `core.elected_official`, `core.rne_publication`, `public.elected_officials`) ; `0004_liens_elu_dirigeant` chaîne sur `0003_elus_rne`.
- `db/migrations/versions/0001_socle.py` : `ops.pipeline_runs` et privilèges (`mairie_web` uniquement `SELECT` sur `public`, aucun accès à `staging`/`core`/`ops`).
- `db/schema-version` : doit passer à `0004_liens_elu_dirigeant` dans le même changement.
- `pipelines/src/mairie_pipeline/rne.py` : réutiliser `AURAY` et `normalize_name`.
- `pipelines/src/mairie_pipeline/cli.py` : ajouter `extract dirigeants [--input PATH]`, activer `match [--run-id UUID] [--rne-run-id UUID]` et étendre `publish --run-id UUID` aux runs de matching ; garder `enrich` inchangée (code 2).
- `pipelines/tests/test_rne.py` : patron de test PostgreSQL via `RNE_TEST_DATABASE_URL` et `rne-auray.csv`.
- `README.md` : documenter l’interface `OfficerSource` pour 5.1, les commandes 1.4 et les contrats aval 1.5/1.6.

## Tasks & Acceptance

**Exécution :**
- [x] `db/migrations/versions/0004_liens_elu_dirigeant.py`, `db/schema-version` : créer `staging.company_officer_snapshot`, `core.company`, `core.match_run`, `core.official_company_link` (index sur `siren` et `official_id`), `core.match_audit`, `core.match_publication` et la vue `public.official_company_links` (sans audit ni champ de naissance) ; passer `db/schema-version` à `0004_liens_elu_dirigeant`.
- [x] `pipelines/src/mairie_pipeline/officers.py`, `pipelines/fixtures/auray_company_officers.json` : définir le protocole `OfficerSource`, le modèle `OfficerCandidate`, la source fixture JSON (`JsonFileOfficerSource`) et la fixture pilote d’Auray couvrant correspondance stricte, homonyme à mois différent et naissance incomplète.
- [x] `pipelines/src/mairie_pipeline/matching.py`, `pipelines/src/mairie_pipeline/cli.py` : implémenter `extract_officers`, `match` (règle stricte versionnée `strict-name-first-birth-ym-v1`, audit interne des rejets) et `publish_match`, puis raccorder `extract dirigeants`, `match` et `publish` dans la CLI sans casser `extract`/`normalize`/`publish` RNE ni `enrich`.
- [x] `pipelines/tests/test_match.py`, `pipelines/tests/test_cli.py` : couvrir normalisation, règle stricte, homonyme, naissance manquante, identité ambiguë, entrée invalide, rejeu idempotent et isolation du rôle `mairie_web` sur PostgreSQL.
- [x] `README.md`, `_bmad-output/implementation-artifacts/sprint-status.yaml` : documenter les commandes 1.4, l’interface `OfficerSource` attendue pour 5.1 et le contrat `public.official_company_links` pour 1.5/1.6 ; passer `1-4-liens-élu-dirigeant-stricts` en `review`.

**Critères d’acceptation :**
- Étant donné les élus normalisés d’Auray et les candidats dirigeants extraits en batch, quand `match` s’exécute, alors `core.official_company_link` n’est créée que lorsque nom normalisé, prénom normalisé, mois et année de naissance concordent exactement, et chaque lien porte sa provenance et la version de règle.
- Étant donné une fixture contenant deux personnes aux mêmes nom et prénom normalisés mais avec des mois de naissance différents, quand `match` s’exécute, alors aucun lien public n’est créé pour le candidat discordant, le candidat est écrit uniquement dans `core.match_audit`, et aucune vue publique ni le rôle `mairie_web` ne l’expose.
- Étant donné un candidat sans mois ou année de naissance dans la source entreprise, quand `match` l’évalue, alors il est rejeté comme incertain en audit interne plutôt que rapproché de manière probabiliste.

## Implementation Notes

- La table `core.match_run` identifie de façon unique un rapprochement par `(code_insee, rne_run_id, officer_snapshot_run_id, matching_rule_version)`, ce qui permet de rejouer `match` sur les mêmes entrées sans doublon et de rapprocher un même instantané dirigeants contre un nouveau run RNE si besoin.
- `public.official_company_links` joint `core.match_publication`, `core.match_run`, `core.official_company_link`, `public.elected_officials` (sur `official_id` et `pipeline_run_id = mr.rne_run_id`) et `core.company` : aucun lien orphelin ne peut apparaître si un nouveau run RNE est publié, et aucun champ de naissance ni d’audit n’est exposé.
- `mypy --strict` a signalé deux variables locales non annotées dans `_match_counts` ; annotées en `int` avant validation finale.

## Spec Change Log

- 2026-12-16 — Approbation du cadrage et de la décision source fixture/interface par le brief de la lane 1.4 (Thomas). Passage direct à l’implémentation en worktree et aux trois revues en session.
- 2026-12-16 — Trois revues exécutées en session (sans outil sous-agent) : recherche à l’aveugle (`min(⌊√67,745 + 1⌋, 10) = 9` pistes), cas limites et lacunes de vérification. Patch appliqué sur `officers.py` (`date.fromisoformat` pour valider le calendrier des `date_de_naissance` au format `AAAA-MM-JJ`) et couvert par un nouveau cas dans `test_match.py` ; Ruff, Mypy et Pytest (33/33) rejoués au vert.

## Review Triage Log

| Angle · piste | Verdict | Éléments vérifiés et décision |
|---|---|---|
| À l’aveugle · upsert `core.company` écrase la lignée d’une société | false | `public.official_company_links` lit `pipeline_run_id`, `source_key` et `source_extracted_at` sur `core.official_company_link`, pas sur `core.company`. |
| À l’aveugle · `core.match_run` laissé avec `matched_at IS NULL` | false | `run_match` s’exécute dans une seule transaction `engine.begin()` ; tout échec annule l’insertion de `core.match_run`. |
| À l’aveugle · statut `ops.pipeline_runs` différent entre `extract dirigeants` et `match` | false | `extract_officers` termine son étape (`succeeded`) ; `match` reste `running` jusqu’à `publish` (même convention que `rne.py`). |
| À l’aveugle · `date_de_naissance` `AAAA-MM-JJ` avec jour invalide (`1982-02-31`) | low | Réel : corrigé par `date.fromisoformat(cleaned)` quand `len(cleaned) == 10` et couvert par `test_match.py`. |
| À l’aveugle · `JsonFileOfficerSource.source_key` ignore le `source_key` du JSON | false | `extract()` lit `data.get("source_key")` et l’enregistre dans `OfficerExtract.source_key` utilisé en base. |
| À l’aveugle · `publish --run-id` inconnu affiche un message RNE | low | Cosmétique : `rne.publish` conserve les messages attendus par `test_rne.py` ; aucune incidence sur les données. |
| À l’aveugle · vue publique vide si un nouveau run RNE est publié sans relancer `match` | false | Invariant volontaire : les UUID d’élus changent entre instantanés RNE ; la jointure sur `mr.rne_run_id` interdit les liens orphelins. |
| À l’aveugle · mois/année de naissance présents dans `core.match_audit` | false | Conforme AD-3 : les champs restreints restent en `staging`/`core`, et `mairie_web` reçoit `permission denied` sur `core`. |
| À l’aveugle · `denomination` ou `role` constitués d’espaces | false | `_optional_str` applique `.strip()` et renvoie `None`, rejeté par `parse_candidate`. |
| Cas limites · doublons de candidats dans le même JSON | false | `UNIQUE` + `ON CONFLICT DO NOTHING` sur `core.official_company_link` et `core.match_audit` ; compteurs relus en base. |
| Cas limites · accents, majuscules, espaces multiples et tirets | false | `rne.normalize_name` réutilisée directement et couverte par `FICTIF` / `Eleonore-Anne` dans la fixture Auray. |
| Cas limites · homonyme RNE présent mais un seul match exact | false | `len(exact_matches) == 1` accepte le lien exact sans faux rejet ; mois différent rejeté en `birth_month_mismatch`. |
| Cas limites · booléen JSON dans `birth_month` ou `birth_year` | false | `isinstance(raw_month, bool)` explicitement rejeté dans `_parse_birth_parts`. |
| Vérification · contrôle `mairie_web` hors pytest | low | Vérifié directement par `psql -U mairie_web` sur la pile Compose (`permission denied` sur `core.match_audit`, `core.official_company_link`, `staging.company_officer_snapshot`). |
| Vérification · date complète invalide non testée | low | Couvert après patch (`1982-02-31` -> `invalid_candidate` dans `test_match.py`). |

## Verification

- Web sous Compose : `npm run lint` (14 fichiers), `npm run typecheck`, `npm test` (8/8) et `npm run build` (via image Docker) — succès.
- Pipeline sous Compose : `ruff check` (0 erreur), `mypy` strict (17 fichiers, 0 erreur), `pytest` (33/33 sur base dédiée `mairie_rne_tests` migrée à `0004_liens_elu_dirigeant`).
- `docker compose up --build --wait` et `bash infra/check-local.sh --env-file .env` : schémas `core,ops,public,staging`, PostgreSQL 17.12 / PostGIS 3.7.0, révision `0004_liens_elu_dirigeant`, santé OK et refus de révision incompatible pour Web et Pipeline.
- Exécution réelle bout-en-bout (`extract` RNE -> `normalize` -> `publish` -> `extract dirigeants` -> `match` -> `publish`, rejeu idempotent identique) : 2 liens stricts acceptés (`560070001`, `560070002`) avec `strict-name-first-birth-ym-v1` et provenance ; 5 candidats incertains consignés uniquement dans `core.match_audit` (`birth_month_mismatch`, `missing_birth_month`, `missing_birth_year`, `missing_birth_date`, `official_missing_birth_date`) ; sous `mairie_web`, seuls les 2 liens acceptés apparaissent dans `public.official_company_links` sans colonne de naissance et l’accès à `core.match_audit`, `core.official_company_link` et `staging.company_officer_snapshot` est refusé (`permission denied`).
