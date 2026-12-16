# Epic 1 Context: Pilote Auray vérifiable

## Goal

Permettre au public de rechercher Auray (56007), d'ouvrir sa fiche communale et de consulter des indicateurs datés et vérifiables issus d'un premier pipeline complet. Auray sert de pilote avant la couverture de la métropole et des DROM.

## Stories

- Story 1.1 : Socle local reproductible
- Story 1.2 : Recherche de commune publique
- Story 1.3 : Élus RNE d'Auray traçables
- Story 1.4 : Liens élu-dirigeant stricts
- Story 1.5 : Biens MAJIC liés et surfaces dédupliquées
- Story 1.6 : Fiche Auray avec synthèse et méthode

## Requirements & Constraints

- Ne consommer que des données ouvertes officielles : référentiel COG ou geo.api.gouv.fr, élus du RNE, dirigeants Annuaire des Entreprises ou RNE-INPI, fichiers MAJIC/DGFiP et cadastre Etalab.
- Dater chaque donnée publiée et conserver la lignée jusqu'au run et à la source. Ne jamais publier les candidats incertains, ni le jour ou le mois de naissance.
- Présenter des liens documentés sans verdict. Couvrir uniquement les biens détenus via des personnes morales, hors EURL/SASU.
- Configurer le runtime par environnement, sans secret versionné. Prévoir l'hébergement UE, la santé web et le suivi des exécutions du pipeline.

## Technical Decisions

- Le pipeline batch possède les écritures : staging conserve les données brutes et restreintes, core normalise les entités, public contient le modèle publiable. Le web ne lit que public et n'écrit que les demandes de rectification dans ops.
- Les cinq étapes doivent rejouer des entrées versionnées sans dupliquer les faits. Les clés comme code_insee, siren et idu restent textuelles.
- Next.js et postgres.js utilisent des requêtes paramétrées pour les endpoints internes au site, sous /api/v1. Le navigateur ne se connecte ni à la base ni aux sources externes pour la recherche. Les listes sont bornées ; les erreurs n'exposent pas les détails internes.
- PostgreSQL/PostGIS est l'unique magasin de vérité. Alembic fournit des migrations ascendantes ; les deux runtimes vérifient la révision au démarrage.
- Le lien élu-dirigeant exige l'égalité du nom et du prénom normalisés et du mois et de l'année de naissance. Le rattachement de biens se fait par SIREN exact ; les agrégats de surfaces dédupliquent les parcelles.
- L'enrichissement ne consomme que les liens acceptés. Les agrégats publient la lignée des sources et ne doivent pas confondre l'absence d'une publication et l'absence de résultat après traitement.

## UX & Interaction Patterns

- La recherche par nom ou code postal suggère des communes à partir de deux caractères. Le raccourci `/` ouvre l’accès au champ, les flèches parcourent les suggestions, Échap ferme la liste et Entrée ou un clic ouvre la fiche. Une absence de résultat reste neutre et ne quitte pas l’accueil.
- La synthèse présente quatre indicateurs, un avertissement méthodologique permanent et les dates de source. Erreurs partielles et absence de liens n'empêchent pas la lecture du reste.

## Cross-Story Dependencies

Le socle local précède la recherche et les imports. Le référentiel communal et les élus alimentent le rapprochement strict, qui conditionne l'enrichissement MAJIC. La fiche assemble les agrégats publiés. Les données de ce pilote servent ensuite à la carte, aux dossiers élus et à la transparence.
