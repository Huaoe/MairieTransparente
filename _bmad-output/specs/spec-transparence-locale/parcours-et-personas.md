# Parcours et personas — Transparence Locale

## Personas

1. **Citoyen engagé** — veut comprendre si un projet PLU ou d'aménagement peut croiser des intérêts économiques locaux.
2. **Journaliste local / enquêteur** — veut vérifier rapidement des liens, citer des sources datées et prioriser une investigation.
3. **Élu d'opposition / association** — veut cartographier l'emprise foncière d'acteurs économiques liés à la majorité municipale.

## Parcours MVP

### Recherche d'une commune

- L'utilisateur saisit un nom de commune ou un code postal.
- L'autocomplétion propose des communes françaises, incluant Auray / 56400 comme cas pilote.
- La sélection ouvre la fiche synthèse de la commune.

### Lecture de la synthèse communale

La synthèse affiche :

- nombre total d'élus ;
- nombre d'élus avec au moins un mandat privé ;
- nombre total de sociétés/SCI liées ;
- surface foncière cumulée identifiée, dédupliquée.

### Exploration cartographique

- Fond vectoriel MapLibre GL / OpenStreetMap.
- Limites communales et parcelles cadastrales issues du Cadastre Etalab.
- Parcelles et locaux détenus par des sociétés liées colorisés.
- Filtres par élu et type de société : SCI, SARL, SAS, etc.
- Bascule de périmètre : commune seule ou périmètre élargi EPCI/département.

### Pop-up parcelle

Au clic, la pop-up affiche :

- référence cadastrale section + numéro ;
- adresse ;
- superficie ;
- nature du bien : terrain, local commercial, habitation ;
- nom et SIREN de la société propriétaire ;
- nom de l'élu lié et nature du rôle : gérant, associé, président.

### Liste et fiches élus

- Tri par nombre de sociétés détenues, nombre de parcelles ou surface totale.
- La fiche élu affiche identité, fonction municipale et date de début de mandat.
- Les sociétés actives sont listées avec dénomination, SIREN, code NAF, rôle de l'élu et date de prise de fonction.
- Les sociétés radiées sont optionnelles et clairement distinguées.
- Chaque bien propose « Zoomer sur la carte ».

## Exigence de lisibilité

L'interface doit éviter toute formulation accusatoire : elle décrit des liens publics vérifiables et leurs limites, sans conclure à une faute ou à un conflit d'intérêts avéré.
