# MairieTransparente

Plateforme citoyenne de transparence locale visant à cartographier les liens publics entre élus municipaux, sociétés/SCI et biens immobiliers détenus par des personnes morales.

> État actuel : **cadrage produit, UX, architecture et découpage epics/stories BMAD finalisés**. Aucun applicatif n'est encore implémenté.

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

## Installation actuelle

Le dépôt contient le socle BMAD + graft :

```bash
npm install
```

Les sources de l'application, l'ETL et l'infrastructure seront ajoutés après le découpage en epics/stories et le sprint planning BMAD.
