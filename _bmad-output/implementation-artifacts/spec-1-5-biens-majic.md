---
title: '1.5 — Biens MAJIC liés et surfaces dédupliquées'
type: 'feature'
created: '2026-12-16'
status: 'in-review'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '55b18af799cb5fbd94b835111cb70ad23427b1ea'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="intention validée par une personne">

## Intent

**Problème :** Il manque la jointure entre les sociétés liées et les biens du cadastre, ainsi que les indicateurs privés et fonciers réels sur la fiche d’Auray (56007).

**Approche :** Importer les fichiers officiels DGFiP du Morbihan, les enrichir avec les liens acceptés de la Story 1.4, publier explicitement le résultat, puis alimenter la synthèse existante.

## Boundaries & Constraints

**Toujours :** SIREN textuel exact à neuf chiffres ; société identifiée par `(pipeline_run_id, siren)` dans le rapprochement. Instantané brut restreint, lignée de source et de run ; aucun résultat avant publication ni après remplacement d’un run amont incompatible. Préserver les enveloppes API et la formulation neutre.

**Jamais :** Publier les candidats incertains, champs de naissance, identifiants internes MAJIC ou lignes sans lien accepté. Donner au rôle web accès à `staging`, `core` ou `ops`. Inclure des géométries, modifier les workflows CI ou cocher les revues humaines.

## I/O & Edge-Case Matrix

| Scénario | Entrée / état | Résultat attendu | Gestion |
|---|---|---|---|
| Enrichissement | Les deux ressources 2026 officielles ; rapprochement publié actif | Droits par SIREN exact, référence cadastrale, adresse si présente, nature, type de droit et lignée | Fichier invalide ou rapprochement absent : échec sans publication |
| Déduplication | Plusieurs élus, sociétés ou droits pour une parcelle | Relations distinctes ; contenance totale ajoutée une fois par IDU | Jamais additionner les subdivisions ni inventer une surface pour un local |
| Rejeu et remplacement | Même entrée logique ; nouveau rapprochement ou RNE | Rejeu sans doublon ; ancien enrichissement incompatible invisible | Publication d’un run incompatible refusée |
| Synthèse | Run actif sans résultat ou source absente | Zéro pour un décompte ou une somme d’éléments identifiés vide ; `null` uniquement sans publication compatible | Métadonnées présentes pour une publication vide |

</frozen-after-approval>

## Code Map

- `0003_elus_rne.py` et `0004_liens_elu_dirigeant.py` : pointeurs actifs, liens publics et séparation des rôles ; le matching public doit correspondre au RNE actif.
- `0006_commune_summary.py` : vue à remplacer sans changer ses colonnes ; joindre les publications pour dissocier métadonnées et présence de lignes.
- `pipelines/src/mairie_pipeline/cli.py` : activer `enrich` et router `publish` vers le nouveau type de run ; ne pas réécrire RNE ou matching.
- `web/lib/commune-summary.ts` et `summary-presentation.ts` : les contrats existants portent déjà les valeurs numériques, les sources et l’état indisponible.

## Tasks & Acceptance

- [x] `db/migrations/versions/0007_biens_majic.py`, `db/schema-version` : instantané, droits, parcelles, publication et vues ; migration ascendante après `0006_commune_summary`.
- [x] `pipelines/src/mairie_pipeline/{majic,cli}.py` : lire les deux membres Morbihan des ZIP DGFiP, rejouer une paire locale du même format, enrichir et publier transactionnellement.
- [x] `pipelines/tests/test_majic.py` et tests CLI : formats réels, rejeu, périmètre, agrégation, rôles et publications vides, remplacées ou absentes.
- [x] `README.md`, méthodologie web et `sprint-status.yaml` : documenter ressources, lignée, règle et limites ; mettre la Story 1.5 à `review`.

## Implementation Notes

- Les deux archives officielles sont vérifiées par SHA-256 ; le snapshot ne stocke que les lignes brutes d’Auray. La lignée MAJIC pointe vers le rapprochement actif et la publication RNE compatible.
- L’API conserve les enveloppes existantes et ajoute `source_date` aux métadonnées DGFiP, sans confondre millésime et extraction. Les sources identifiées comme fixtures sont signalées dans la fiche.

## Spec Change Log

- Approbation du cadrage par l’utilisateur : archives DGFiP 2026 réelles et témoin dirigeants synthétique isolé. L’extracteur INPI officiel reste à livrer en Story 5.1.
- Relecture en session, avec le contexte fourni par Graft : inspection du diff, cas limites et lacunes de vérification. Aucun sous-agent indépendant n’a été lancé : la version installée de Graft ne fournit pas de commande de délégation. La contenance d’une parcelle ne doit pas passer pour la surface de ses locaux : projection corrigée et test PostgreSQL ajouté. Le total par IDU est inchangé.

## Review Triage Log

| Vérification | Verdict | Preuve ou traitement |
|---|---|---|
| Contenance attribuée aux locaux | medium — corrigé | `public.property_rights.surface_m2` reste NULL pour un local, même si sa parcelle a une contenance connue ; assertion dans `test_majic.py`. |
| Double contenance DGFiP | false | L’en-tête vérifie les deux positions et la contenance parcellaire est lue avant le SUF ; le test passe avec subdivisions. |
| Donnée hors Auray | false | `_read_rows` sélectionne par code département + commune ; la fixture hors commune est exclue. |
| Rapprochement par SIREN incomplet | false | La regex valide les neuf chiffres puis l’appartenance exacte aux SIREN publics est requise ; la fixture à dix chiffres et le candidat rejeté sont exclus. |
| Duplication lors du rejeu | false | La paire de CSV réordonnée restitue le même run ; la clé du droit exclut le SUF et la parcelle est unique par IDU. |
| Données obsolètes après changement amont | false | Les vues conditionnent l’accès aux pointeurs actifs compatibles ; test avec changement de matching et de RNE. |
| Zéro confondu avec une source absente | false | Le test PostgreSQL et le parcours HTTP vérifient séparément NULL avant publication et zéro après publication vide. |
| Fixture confondue avec la source DGFiP officielle | false | La CLI sépare les chemins et vérifie les empreintes des ZIP officiels ; le test web vérifie le signalement des jeux de test. |

## Design Notes

Les fichiers du [catalogue DGFiP](https://www.data.gouv.fr/datasets/fichiers-des-locaux-et-des-parcelles-des-personnes-morales/) sont accessibles sans compte : `PM_26_NB_560.csv` (1 896 lignes Auray) et `PM_26_B_560.csv` (5 938). Ancrer le millésime au 1er janvier 2026. Le CSV parcellaire distingue deux colonnes « Contenance » : seule la première est la surface totale de la parcelle (centiares, soit m²). Les locaux ne donnent pas de surface. Publier le type de droit DGFiP sans l’assimiler systématiquement à la propriété.

La contenance n’entre dans le total communal que si au moins un droit sur la parcelle est rattaché à un lien accepté par SIREN exact. Un droit sur un local seul ne vaut pas droit sur le terrain : sa référence parcellaire reste publiée, mais sa contenance ne compte pas, même si elle est connue dans le fichier parcellaire.

## Verification

- Compose sur base vide et `infra/check-local.sh` ; lint, typecheck, tests et build web ; Ruff, mypy et pytest avec PostgreSQL.
- Référentiel → RNE → matching → MAJIC → publication → API Auray ; exécuter un témoin positif isolé en utilisant les fixtures, sans les présenter comme des données officielles.
