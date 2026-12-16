---
title: 'Story 1.2 : Recherche de commune publique'
type: 'feature'
created: '2026-12-16'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '6d2ccb837e919474f20ce8d9384daa776bce340b'
context:
  - '{project-root}/_bmad-output/specs/spec-transparence-locale/donnees-et-pipeline.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md'
---

<frozen-after-approval reason="intention validée">

## Intent

**Problème :** Le citoyen ne peut pas encore retrouver une commune depuis l’accueil.

**Approche :** Importer le référentiel communal officiel en batch ; rechercher dans le modèle publié et ouvrir la fiche avec le code INSEE stable.

## Boundaries & Constraints

**Toujours :** Révision ascendante `0002_communes` après `0001_socle` et mise à jour de `db/schema-version`. Provenance, date d’extraction et exécution traçables ; rejeu sans doublons. Le rôle web lit `public` via SQL paramétré. API de liste bornée sous `/api/v1`. Respect d’UX-DR6, UX-DR16 et UX-DR19.

**Jamais :** Pas de source tierce appelée par le navigateur, de fichier de données national versionné, ni de fiche de synthèse (story 1.6).

## I/O & Edge-Case Matrix

| Situation | Entrée | Attendu | Échec |
|---|---|---|---|
| Import | Référentiel national JSON ou fixture compatible | Nom, code INSEE, codes postaux, département, EPCI facultatif et lignée | Une entrée invalide ne publie aucune ligne |
| Recherche | Moins de deux caractères | Pas de requête ni de résultat affiché | — |
| Correspondances | « Au » ou « 56400 » | Liste : nom, code postal, département ; accès clavier et pointeur | Une réponse obsolète ne remplace pas la recherche courante |
| Liste vide | Aucune commune correspondante | « Aucune commune ne correspond. Vérifiez l’orthographe ou le code postal. » et possibilité d’effacer | Aucune redirection |
| Service indisponible | Échec API | Message neutre distinct de l’état vide | Aucun détail interne |

</frozen-after-approval>

## Code Map

- `db/migrations/versions/0001_socle.py` : rôles et registre existants à réutiliser ; ne pas modifier cette révision.
- `pipelines/src/mairie_pipeline/cli.py` : intégrer l’import sous `extract communes`, sans renommer les cinq commandes. `schema.require_schema` reste le garde-fou.
- `web/lib/schema.ts` : réutiliser `database()`. `web/app/api/health/route.ts` : modèle de route dynamique.
- `web/app/page.tsx` : remplacer l’accueil du socle par la recherche. UX : champ de recherche, `/`, flèches, Entrée, Échap et Tab.

## Tasks & Acceptance

- [x] `db/migrations/versions/0002_communes.py`, `db/schema-version` : créer le stockage de la source et du référentiel normalisé, puis la vue publique.
- [x] `pipelines/src/mairie_pipeline/{cli,communes}.py` : télécharger ou rejouer le JSON de geo.api.gouv.fr, valider puis publier transactionnellement ; enregistrer le statut du run.
- [x] `web/app/api/v1/communes/search/route.ts`, `web/lib/communes.ts` : recherche par préfixe du nom ou du code postal, classement stable et réponse bornée.
- [x] `web/app/{page.tsx,commune-search.tsx,commune/[code_insee]/page.tsx}` : recherche accessible et fiche provisoire.
- [x] `pipelines/tests/`, `web/tests/`, `README.md` : tester les cas limites et documenter l’import et sa vérification.

**Critères :**
- Étant donné le référentiel officiel, quand l’étape d’import s’exécute, alors `public.communes` publie les champs et la lignée attendus ; Auray porte les codes `56007` et `56400`.
- Étant donné l’accueil, quand l’utilisateur saisit « Au » ou « 56400 », alors les suggestions proviennent uniquement de `/api/v1/communes/search` et une sélection au clavier ou au pointeur ouvre `/commune/56007`.
- Étant donné une recherche sans correspondance, quand l’API répond avec une liste vide, alors l’accueil affiche le message neutre et reste en place.

## Implementation Notes

- `extract communes` conserve la CLI historique. Le batch officiel a importé 34 969 communes. Le classement par population, après un nom exact, garde Auray (7ᵉ sur « Au ») dans les dix suggestions sans exception locale.
- Le rejeu de la fixture conserve cinq communes uniques. Un import invalide est enregistré en échec sans écraser la publication ; le rôle web n’a accès qu’à la vue publique.
- La fiche provisoire lit le nom et affiche le code INSEE ; elle ne préjuge pas de la synthèse de la story 1.6.

## Spec Change Log

- 2026-12-16 — Planification, implémentation et vérification dans le worktree dédié, après `graft build` et `graft ask`. Faute de sous-agent autorisé, étapes et points de contrôle exécutés dans la lane ; le contexte de l’épic a été actualisé à partir de l’UX finale.
- 2026-12-16 — Trois angles de revue exécutés dans la session : recherche à l’aveugle (min(⌊√40,251 + 1⌋, 10) = 7 pistes), parcours des cas limites (branches, suppressions et affirmations), et lacunes de vérification (appelants, assertions unitaires, Compose et navigateur). Aucun écart bloquant aux critères.

## Review Triage Log

| Angle · piste | Verdict | Éléments vérifiés et décision |
|---|---|---|
| À l’aveugle · Auray tronquée par la limite | false | Sur 390 correspondances du référentiel national, Auray est 7ᵉ dans les 10 résultats réels de « Au ». |
| À l’aveugle · Une commune ayant plusieurs codes postaux afficherait le mauvais | false | Pour la saisie postale, l’option sélectionne le code qui commence par la saisie. L’API retrouve Paris sur `75020`, présent dans son tableau sans être en première position. |
| À l’aveugle · Lecture du brut ou du registre par le web | false | Le rôle ne dispose pas de `USAGE` sur `staging` et `core`, ni sur `ops` selon la migration socle. Le contrôle Compose vérifie les permissions de la vue et les deux premiers refus. |
| À l’aveugle · Les caractères du motif SQL élargiraient la recherche | false | Le motif paramétré échappe `!`, `%` et `_` ; la requête réelle `%_` renvoie une liste vide. |
| À l’aveugle · Un code absent du nouveau batch reste publié | low | L’upsert ne supprime pas les lignes absentes, notamment pour permettre un rejeu partiel. Le retrait des codes historiques n’est pas demandé pour ce pilote. |
| À l’aveugle · L’arrêt forcé du processus peut laisser un run `running` | low | Le statut initial est validé avant l’import ; le traitement contrôle les exceptions ordinaires mais pas l’arrêt forcé du processus. Aucune publication partielle grâce à la transaction. |
| À l’aveugle · Les ligatures ne sont pas translittérées | low | Les accents sont neutralisés mais `œ` et `oe` restent distincts. La recherche orthographique exacte reste possible ; la tolérance aux ligatures n’est pas spécifiée. |
| Cas limites · Retour tardif d’une requête antérieure | false | Vérifié dans Chrome avec « Au » suspendu puis « Ajaccio » ; la réponse périmée ne remplace pas la liste courante. |
| Cas limites · Perte de la commande historique `extract` | false | L’analyseur conserve le sous-argument optionnel ; l’aide des cinq étapes et le refus de révision de la commande historique passent dans `infra/check-local.sh`. |
| Vérification · SQL et parcours navigateur hors suites unitaires | false | Les tests unitaires ne traversent pas ces frontières ; les vérifications d’intégration exécutées ont lu la vue et l’API réelles et testé clavier, pointeur, absence de résultat et trafic dans Chrome. |

## Verification

- Web : `npm run lint` (14 fichiers), `npm run typecheck`, `npm test` (8 tests), `npm run build` (compilation Next.js réussie).
- Pipeline : `ruff check --config pyproject.toml . ../db/migrations`, `mypy src tests ../db/migrations` (10 fichiers), `pytest` (18 tests).
- Compose : Web, Caddy et PostgreSQL sains ; migration à `0002_communes`, fixture importée et rejouée, export officiel vérifié, `infra/check-local.sh` réussi (santé et refus des deux runtimes sur révision incompatible).
- Chrome : quatre captures (nom, code postal, absence de résultat, fiche provisoire) et vérification du clavier, de la sélection au pointeur, du trafic réseau, des réponses obsolètes et du message d’erreur.
