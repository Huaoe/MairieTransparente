# Données et pipeline — Transparence Locale

## Sources officielles

| Domaine | Source | Format / accès | Champs ou clés utiles |
|---|---|---|---|
| Référentiel communal | geo.api.gouv.fr / Code officiel géographique | API ou export batch | nom commune, code INSEE, codes postaux, département, EPCI |
| Élus municipaux | Répertoire National des Élus (RNE) via data.gouv.fr | CSV | nom, prénom, date de naissance, code INSEE commune, fonction |
| Entreprises et dirigeants | API Recherche d'Entreprises / Annuaire des Entreprises / base RNE-INPI | API ou fichiers; canal bulk national à confirmer | SIREN, dénomination, rôle dirigeant, nom/prénom, mois/année de naissance |
| Biens des personnes morales | Fichiers locaux et parcelles des personnes morales (MAJIC) via data.gouv.fr / DGFiP | CSV départementaux publics en Licence Ouverte 2.0, ressources disponibles jusqu'à la situation 2026 | SIREN, IDU parcelle, local, nature du bien, surface |
| Géométries cadastrales | Cadastre Etalab | GeoJSON / PMTiles | IDU, polygone parcelle, commune, section, numéro |

## Pipeline cible

1. Ingestion batch mensuelle ou trimestrielle des fichiers/API sources.
2. Normalisation des identités et des identifiants territoriaux.
3. Croisement élu ↔ dirigeant uniquement sur nom + prénom + mois/année de naissance.
4. Jointure société ↔ biens personnes morales sur SIREN.
5. Jointure parcelle ↔ géométrie sur IDU.
6. Chargement dans PostgreSQL/PostGIS avec index spatiaux et tables de traçabilité.
7. Exposition à l'application des indicateurs communaux, fiches élus, sociétés, parcelles et métadonnées de mise à jour.

## Règles de gestion

- Aucun score probabiliste d'homonymie ne doit être affiché comme un lien établi.
- Les liens incertains restent hors interface publique et peuvent être journalisés en interne pour audit.
- Les surfaces sont dédupliquées par parcelle dans les totaux communaux, même si plusieurs élus sont liés à la même société propriétaire.
- Chaque enregistrement exposé garde sa source et sa date d'extraction ou de mise à jour.

## Indicateurs attendus

- Nombre total d'élus de la commune.
- Nombre d'élus ayant au moins un mandat privé.
- Nombre de sociétés/SCI liées.
- Surface foncière cumulée identifiée, dédupliquée.
- Répartition par forme juridique et par élu.

## Règles d'échelle et de rejeu

- Les fichiers MAJIC étant départementaux, le pipeline doit pouvoir traiter et rejouer un département indépendamment.
- La distribution cartographique, l'orchestration et l'audit des homonymes sont fixés par `ARCHITECTURE-SPINE.md` (AD-3, AD-6, AD-9).
