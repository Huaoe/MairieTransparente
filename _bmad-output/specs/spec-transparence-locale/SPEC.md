---
id: SPEC-transparence-locale
companions:
  - donnees-et-pipeline.md
  - parcours-et-personas.md
  - conformite-rgpd.md
  - evolutions-post-mvp.md
  - ../../planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md
  - ../../planning-artifacts/ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md
  - ../../planning-artifacts/architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md
sources:
  - ../../planning-artifacts/prd-transparence-locale.md
---

> **Contrat canonique.** Ce SPEC et les fichiers listés dans `companions:` forment le contrat complet de ce qu'il faut construire, tester et valider. Le document dans `sources:` sert à la traçabilité narrative.

# Transparence Locale

## Why

Les données publiques sur les mandats privés et le patrimoine immobilier sociétaire des élus municipaux existent, mais sont dispersées dans des bases administratives difficiles à croiser. Citoyens, journalistes locaux, élus d'opposition et associations ont besoin d'une lecture simple, cartographique et traçable de ces liens à l'échelle d'une commune afin d'identifier les situations pouvant relever d'un conflit d'intérêts.

## Capabilities

- **CAP-1**
  - **intent:** L'utilisateur peut trouver une commune française par nom ou code postal pour ouvrir son analyse locale.
  - **success:** Une recherche « Auray » ou « 56400 » affiche la commune pilote attendue avec autocomplétion et permet d'ouvrir sa fiche.
- **CAP-2**
  - **intent:** L'utilisateur peut consulter une synthèse communale des élus, sociétés liées et surfaces identifiées.
  - **success:** La fiche commune affiche le nombre total d'élus, le nombre d'élus avec au moins un mandat privé, le nombre de sociétés/SCI liées et la surface foncière cumulée sans double comptage.
- **CAP-3**
  - **intent:** L'utilisateur peut visualiser sur une carte les parcelles et locaux détenus par des sociétés liées aux élus, puis filtrer par élu, type de société et périmètre géographique.
  - **success:** La carte charge les limites communales et parcelles concernées en moins de 2 secondes pour une commune de référence et permet au minimum les filtres élu, forme juridique et commune/EPCI-département.
- **CAP-4**
  - **intent:** L'utilisateur peut comprendre pourquoi une parcelle est reliée à un élu en consultant le détail cadastral, sociétaire et fonctionnel de la relation.
  - **success:** Le clic sur une parcelle affiche référence cadastrale, adresse, superficie, nature du bien, société propriétaire avec SIREN, élu lié et rôle de l'élu.
- **CAP-5**
  - **intent:** L'utilisateur peut parcourir les élus, leurs sociétés et leurs biens, puis naviguer d'un bien vers sa position cartographique.
  - **success:** La liste peut être triée par nombre de sociétés, nombre de parcelles ou surface totale ; chaque fiche élu liste les sociétés actives, leurs informations clés et un bouton « Zoomer sur la carte » par bien.
- **CAP-6**
  - **intent:** L'utilisateur peut évaluer la portée et la fraîcheur des données grâce à une transparence méthodologique visible en permanence.
  - **success:** L'interface affiche l'avertissement sur le périmètre personnes morales, les dates de mise à jour RNE/INPI/DGFiP et un accès au mécanisme de rectification.
- **CAP-7**
  - **intent:** Le système peut alimenter l'application par croisement batch mensuel ou trimestriel des sources Open Data retenues.
  - **success:** Un pipeline rejouable produit en base spatiale les élus, liens élu-société, biens des personnes morales et géométries de parcelles pour 100 % des communes couvertes par le RNE.

## Constraints

- Une correspondance élu-dirigeant n'est acceptée que si nom, prénom et mois/année de naissance concordent strictement ; tout homonyme incertain est exclu plutôt qu'affiché.
- Les données doivent provenir exclusivement de sources Open Data officielles : RNE/data.gouv.fr pour les élus, geo.api.gouv.fr/COG pour le référentiel communal, Annuaire des Entreprises ou RNE-INPI pour les mandats, MAJIC/DGFiP pour les biens des personnes morales, Cadastre Etalab pour les géométries.
- Le MVP n'affiche jamais les biens détenus en nom propre et ne couvre que les biens détenus via des personnes morales, hors EURL/SASU.
- Le jour exact de naissance ne doit pas être exposé publiquement ; seule l'année peut être affichée si nécessaire.
- L'hébergement doit rester dans l'Union Européenne et le traitement doit respecter RGPD/CNIL, y compris un droit de rectification opérationnel.
- Une même parcelle détenue par une SCI liée à plusieurs élus est visible sur chaque fiche concernée mais comptée une seule fois dans les totaux communaux.
- La couverture cible du MVP est la France métropolitaine et les DROM, avec Auray (56007) comme commune pilote.

## Non-goals

- Pas d'affirmation automatisée qu'un conflit d'intérêts existe : la plateforme expose des liens publics et leur traçabilité, sans verdict.
- Pas de biens en nom propre, pas d'EURL/SASU dans le périmètre MVP.
- Pas de prix ou historique de transaction DVF dans le MVP.
- Pas de zonage urbanisme GPU dans le MVP.
- Pas de remontée des chaînes de détention/bénéficiaires effectifs au-delà du lien direct élu-société dans le MVP.
- Pas d'export CSV/PDF dans le MVP.

## Success signal

Sur Auray, un utilisateur non technique peut rechercher la commune, voir ses indicateurs, repérer une parcelle liée à une société d'élu sur la carte en moins de 2 secondes, ouvrir la preuve de la relation avec sources datées, et comprendre explicitement ce que les données couvrent ou ne couvrent pas.

## Open Questions

- Quel mode d'accès bulk RNE/INPI et quels champs dirigeants exacts sont exploitables à l'échelle nationale ?
- Quel provider/budget exact retenir avant déploiement public : VPS simple, base managée européenne ou Supabase ?
- Quelle cadence exacte de rafraîchissement retenir après mesure de la première passe nationale : mensuelle ou trimestrielle ?
- Le périmètre élargi doit-il être EPCI, département, ou les deux ?
- Qui pilote la revue des rectifications et quelle durée de conservation appliquer avant production ?
