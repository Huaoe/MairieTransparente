# MairieTransparente

Plateforme citoyenne de transparence locale visant à cartographier les liens publics entre élus municipaux, sociétés/SCI et biens immobiliers détenus par des personnes morales.

> État actuel : **cadrage produit BMAD initialisé**. Aucun applicatif n'est encore implémenté.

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
| [`_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md`](./_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md) | Direction visuelle UX initiale — draft à valider |
| [`_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md`](./_bmad-output/planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md) | Architecture d'information, comportements, états et parcours — draft à valider |

## Processus BMAD préparé

1. **Spécification — initialisée** : transformer le PRD en `SPEC.md` + compagnons.
2. **Élicitation — non retenue pour l'instant** : Thomas a choisi de garder le cadrage initial ; elle reste disponible pour challenger les questions ouvertes.
3. **UX — initialisée** : `DESIGN.md` et `EXPERIENCE.md` existent en draft et doivent être validés avant `status: final`.
4. **Architecture — prochaine étape** : utiliser `bmad-architecture` pour décider frontend, backend, ETL, PostGIS, tuiles cadastrales et hébergement.
5. **Épics et stories** : utiliser `bmad-create-epics-and-stories` pour découper le MVP en stories indépendamment livrables.
6. **Sprint planning** : utiliser `bmad-sprint-planning` pour ordonner les stories et initialiser le statut sprint.
7. **Build** : utiliser `bmad-build` ou `bmad-build-auto`, en passant systématiquement par `graft` conformément à [`AGENTS.md`](./AGENTS.md).
8. **Revue** : utiliser `bmad-code-review` puis `bmad-retrospective` après chaque epic ou release.

## Questions ouvertes à trancher

- Confirmer **Next.js/React** plutôt que Vue.js.
- Vérifier si l'accès MAJIC/DGFiP public suffit ou si une licence/demande spécifique est nécessaire.
- Choisir la cadence de rafraîchissement MVP : mensuelle ou trimestrielle.
- Définir le périmètre élargi : EPCI, département, ou les deux.

## Stack cible proposée

- **Frontend :** Next.js/React ou Vue.js, Tailwind CSS, MapLibre GL JS.
- **Backend/data :** Python, Pandas, GeoPandas, SQLAlchemy.
- **Base :** PostgreSQL + PostGIS.
- **Carte :** Cadastre Etalab, OpenStreetMap, PMTiles ou tuiles vectorielles selon l'architecture retenue.
- **Hébergement :** Union Européenne, Scaleway ou OVH.

## Installation actuelle

Le dépôt contient le socle BMAD + graft :

```bash
npm install
```

Les sources de l'application, l'ETL et l'infrastructure seront ajoutés après les étapes UX/architecture BMAD.
