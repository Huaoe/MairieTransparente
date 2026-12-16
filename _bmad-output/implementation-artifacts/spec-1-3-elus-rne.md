---
title: "Élus RNE d’Auray traçables"
type: feature
created: '2026-12-16'
status: done
route: dispatch
review_loop_iteration: 0
baseline_commit: 6d2ccb837e919474f20ce8d9384daa776bce340b
context:
  - _bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md
  - _bmad-output/specs/spec-transparence-locale/donnees-et-pipeline.md
  - _bmad-output/specs/spec-transparence-locale/conformite-rgpd.md
---

<frozen-after-approval reason="intention validée par le responsable">

## Intent

Alimenter le pilote d’Auray (56007) avec les élus municipaux du Répertoire national des élus. Les étapes `extract`, `normalize` et `publish` rendent les élus et mandats vérifiables, rejouables et utilisables par les stories 1.4 et 1.6.

## Boundaries & Constraints

**Toujours :** garder les lignes brutes d’Auray dans `staging`, avec URL, empreinte du fichier et date d’extraction ; garder le mois et l’année de naissance et les noms normalisés dans `core`. Chaque ligne publiée porte `pipeline_run_id`, `source_key` et `source_extracted_at` ; la publication est atomique.

**Jamais :** exposer le jour ou le mois de naissance, y compris via un identifiant dérivé. Omettre aussi l’année tant qu’aucun besoin public ne la justifie. Ne pas dépendre de `public.communes`, ajouter de workflow CI, ni implémenter le rapprochement ou l’API de synthèse.

## I/O & Edge-Case Matrix

| Situation | Entrée | Résultat |
|---|---|---|
| Import | CSV municipal officiel ou petite fixture, code 56007 | Instantané et identifiant de run réutilisable ; aucune autre commune conservée. |
| Rejeu | Mêmes octets et périmètre | Même run logique ; pas de doublon, ni changement de la date d’extraction. |
| Donnée partielle | Fonction ou naissance manquante | Le mandat municipal reste exploitable ; aucun mois ni aucune année inventés. |
| Entrée invalide | Schéma CSV incompatible, mandat illisible ou aucune ligne d’Auray | Échec explicite ; aucune nouvelle publication, aucune donnée personnelle dans les erreurs. |

</frozen-after-approval>

## Code Map

- `pipelines/src/mairie_pipeline/cli.py` : cinq sous-commandes ; conserver la vérification `require_schema` avant traitement.
- `db/migrations/versions/0001_socle.py` : `ops.pipeline_runs`, frontières des schémas et privilèges distincts.
- `infra/check-local.sh` : vérifie santé, révision et refus d’un schéma incompatible via Compose.
- `_bmad-output/planning-artifacts/epics.md` : AC 1.3 et contrats aval 1.4/1.6.

## Tasks & Acceptance

- [x] `db/migrations/versions/0003_elus_rne.py`, `db/schema-version` : créer les instantanés, les élus et mandats par run, puis un read model public à colonnes explicites. Partir de `0001_socle` ; après la fusion de 1.2, rechaîner sur `0002_communes` et aligner la version attendue.
- [x] `pipelines/src/mairie_pipeline/{cli,rne}.py` : télécharger le CSV municipal via son permalien data.gouv.fr, identifier le run par contenu et périmètre, valider et normaliser, puis basculer la publication vers le run préparé. Conserver `match` et `enrich` inchangées.
- [x] `pipelines/tests/` : fixture synthétique au format réel ; couvrir filtrage, normalisation, échec, rejeu et projection publique. Vérifier aussi sur la source officielle.
- [x] `README.md`, `_bmad-output/implementation-artifacts/sprint-status.yaml` : documenter les commandes et les contrats aval ; passer 1.3 en `review`.

**Critères d’acceptation :**
- Étant donné le CSV RNE contenant Auray, quand les trois étapes rejouent deux fois les mêmes entrées, alors l’instantané brut existe, `core` contient élus et mandats sans doublons et chaque ligne publique possède sa lignée datée.
- Étant donné une naissance complète, quand le run est publié, alors l’inspection directe des vues confirme l’absence de date et de mois de naissance ; le mois et l’année restent disponibles dans `core` pour 1.4.

## Implementation Notes

- Les UUID publics sont aléatoires et propres à l’instantané. La clé d’identité utilisée pour la déduplication reste dans `core` ; le jour de naissance n’est conservé que dans le CSV brut en `staging`.
- Le premier essai réel a révélé le format ISO `AAAA-MM-JJ` (33 dates de naissance, 33 dates de mandat et 10 dates de fonction). L’échec n’a rien publié ; après correction et adaptation de la fixture, le même run a pu reprendre.
- Le premier Ruff a signalé deux lignes SQL de 101 caractères ; elles ont été coupées sans modifier les requêtes.

## Spec Change Log

- 2026-12-16 — Approbation du cadrage par le brief de la lane, explicitement confirmée. Suite des points de contrôle sans interruption, sans délégation.
- 2026-12-16 — Trois revues exécutées dans la session, sans sous-agent : recherche à l’aveugle, cas limites et lacunes de vérification. Recherche à l’aveugle : min(⌊√34,236 + 1⌋, 10) = 6 pistes. La revue de vérification a rendu explicite le lancement du test PostgreSQL dans les gates documentés. Conserver les deux rejouages réels et l’inspection sous le rôle web.

## Review Triage Log

| Angle · piste | Verdict | Éléments vérifiés et décision |
|---|---|---|
| À l’aveugle · même entrée enregistrée deux fois | false | Verrou puis unicité de la source, de la commune et de l’empreinte ; preuve réelle avec le même UUID et des comptes identiques. |
| À l’aveugle · identifiant public dérivé de la naissance | false | `gen_random_uuid()` pour les élus et les mandats ; `uuid4()` pour le run. L’empreinte de l’identité n’apparaît dans aucune vue. |
| À l’aveugle · publication avant normalisation | false | `publish` exige `normalized_at` et ne change le pointeur actif que dans une transaction ; pytest vérifie le refus sans changer la publication. |
| À l’aveugle · mandat absent si la fonction est vide | false | Un mandat de conseiller est créé avant la branche portant sur la fonction. Le rejeu réel compte 33 mandats de conseiller et 10 fonctions. |
| À l’aveugle · accès web aux tables brutes via les vues | false | Les vues listent leurs colonnes ; inspection SQL sous `mairie_web` : aucun droit d’usage sur `staging`, `core` et `ops`. |
| À l’aveugle · un vieux snapshot peut redevenir public | false | La commande exige l’UUID explicite ; republier un snapshot plus ancien est un rejeu volontaire documenté et ne modifie pas la date source. |
| Cas limites · homonymes sans naissance | low | Dans un même run, deux noms normalisés identiques sans date ne peuvent être distingués par la source. Aucun des 33 élus du fichier réel n’est dans ce cas ; 1.4 doit écarter toute identité sans mois ou année. |
| Cas limites · lecture HTTP incomplète | low | `IncompleteRead` n’est pas un `OSError` ; une coupure peut afficher une trace avec des longueurs, mais aucune ligne brute ni écriture en base. Pas de nouveau comportement de reprise réseau ajouté. |
| Cas limites · retrait de la garde de version ou du comportement de `match`/`enrich` | false | Les cinq commandes passent encore par `require_schema` ; ces deux commandes gardent le code 2 quand le schéma est compatible. Aucune divergence avec les critères d’acceptation. |
| Vérification · test PostgreSQL sauté dans la commande locale par défaut | medium | Le test dépend de `RNE_TEST_DATABASE_URL`. Gate documenté avec création et migration d’une base dédiée ; le test a été exécuté avec cet environnement (14/14). |
| Vérification · disponibilité du permalien hors suite hors ligne | low | Les tests utilisent une fixture pour ne pas dépendre d’un service externe. Les deux appels CLI par défaut ont téléchargé le CSV officiel et retrouvé le même instantané. |

## Verification

- Web sous Compose : lint (9 fichiers), typecheck, 4 tests et compilation Next.js réussis.
- Pipeline sous Compose : Ruff réussi, mypy sans erreur (10 fichiers), pytest 14/14 sur une base PostgreSQL dédiée migrée.
- `docker compose up --build --wait` et `infra/check-local.sh` : quatre schémas, PostgreSQL 17.12 / PostGIS 3.7.0, révision `0003_elus_rne`, santé et refus des révisions incompatibles.
- CSV officiel, deux passages : run `f257022a-8f39-4b2d-a742-699402030f0a`, 1 instantané de 33 lignes, 33 élus et 43 mandats en `core` comme en `public` aux deux passages. 33 élus ont mois et année en interne. Vue inspectée sous `mairie_web` : 0 colonne de naissance, 0 ligne sans provenance ; aucun accès aux schémas privés.
