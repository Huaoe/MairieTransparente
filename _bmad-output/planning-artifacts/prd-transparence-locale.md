# PRD : Plateforme « Transparence Locale »

**Version :** 1.0  
**Statut :** Brouillon / Prêt pour revue technique  
**Cible géographique initiale :** France métropolitaine et DROM (exemple pilote : Auray — 56007)

## 1. Vision et objectifs du produit

### 1.1 Problème

Les données permettant d'identifier les mandats privés (entreprises, SCI) et le patrimoine immobilier professionnel/sociétal des élus municipaux sont publiques en Open Data, mais dispersées dans plusieurs bases administratives complexes. Le grand public, les journalistes locaux et les associations citoyennes n'ont pas d'outil simple pour visualiser ces liens à l'échelle d'une commune.

### 1.2 Solution

Créer une application web interactive et cartographique permettant, en entrant le nom d'une commune, de visualiser la liste de ses élus municipaux, les sociétés/SCI qu'ils dirigent ou détiennent, et la localisation sur une carte des parcelles et locaux détenus par ces sociétés.

### 1.3 Objectifs clés (KPIs)

- **Performance :** temps de chargement de la carte et des données d'une commune < 2 secondes.
- **Couverture :** 100 % des communes françaises disponibles via le Répertoire National des Élus (RNE).
- **Fiabilité :** zéro faux positif lié aux homonymes (croisement strict par nom, prénom et date de naissance).

## 2. Utilisateurs cibles (personas)

1. **Le citoyen engagé :** souhaite s'informer sur les potentiels conflits d'intérêts lors d'un vote du Plan Local d'Urbanisme (PLU) ou d'un projet d'aménagement.
2. **Le journaliste local / enquêteur :** a besoin d'exporter rapidement des données vérifiées (sources officielles datées) pour étayer un article.
3. **L'élu d'opposition / association :** cherche à cartographier l'emprise foncière des acteurs économiques liés à la majorité municipale.

## 3. Périmètre fonctionnel (MVP)

### 3.1 Recherche et sélection de commune (page d'accueil)

- Barre de recherche avec autocomplétion : recherche par nom de commune ou code postal (ex. Auray, 56400).
- Fiche synthèse de la commune : nombre total d'élus, nombre d'élus ayant au moins un mandat privé, nombre total de sociétés/SCI liées, surface foncière cumulée identifiée.

### 3.2 Vue cartographique interactive (cœur du produit)

- Fond de carte vectorielle (MapLibre GL / OpenStreetMap) avec limites communales et parcelles cadastrales (couche Cadastre Etalab).
- Marqueurs et polygones : colorisation des parcelles et locaux détenus par des sociétés liées aux élus. Filtres par élu ou type de société (SCI, SARL, SAS, etc.).
- Périmètre élargi (toggle) : afficher uniquement les biens dans la commune OU dans tout le département / l'intercommunalité (EPCI).
- Pop-up au clic sur une parcelle :
  - référence cadastrale (section + numéro) et adresse ;
  - superficie et nature du bien (terrain, local commercial, habitation) ;
  - nom et SIREN de la société propriétaire ;
  - nom de l'élu lié et nature de son rôle (gérant, associé, président).

### 3.3 Liste et fiches détaillées des élus (panneau latéral / onglet)

- Classement / filtres : tri des élus par nombre de sociétés détenues, nombre de parcelles ou surface totale.
- Fiche élu :
  - identité, fonction municipale (maire, adjoint, conseiller) et date de début de mandat ;
  - liste des sociétés et SCI actives (et radiées en option) : dénomination, SIREN, code NAF, rôle de l'élu, date de prise de fonction ;
  - liste des biens immobiliers rattachés à chaque société avec bouton « Zoomer sur la carte ».

### 3.4 Transparence méthodologique et mentions légales (obligatoire)

- Bandeau d'avertissement permanent : les données ne couvrent que les biens détenus via des personnes morales (hors EURL/SASU) et jamais les biens en nom propre.
- Traçabilité : affichage de la date de mise à jour de chaque source de données (RNE, INPI, DGFiP).

## 4. Architecture des données (data pipeline)

Le système repose sur un traitement batch (ETL) exécuté mensuellement ou trimestriellement, alimentant une base relationnelle et spatiale.

### 4.1 Sources de données (100 % Open Data)

1. **Élus :** Répertoire National des Élus (RNE) via data.gouv.fr (CSV). Champs clés : nom, prénom, date de naissance, code INSEE commune, fonction.
2. **Entreprises & dirigeants :** API Recherche d'Entreprises (Annuaire des Entreprises) / Base RNE de l'INPI. Requête croisée sur nom + prénom + mois/année de naissance pour récupérer les SIREN et rôles.
3. **Patrimoine immobilier :** fichiers des locaux et parcelles des personnes morales (MAJIC) via data.gouv.fr (CSV départementaux). Jointure sur le SIREN pour récupérer l'IDU (identifiant unique de parcelle).
4. **Géométrie :** Cadastre Etalab (GeoJSON / PMTiles) pour convertir l'IDU en polygones affichables sur la carte.

### 4.2 Règles de gestion et déduplication

- **Gestion des homonymes :** une correspondance entre un élu et un dirigeant d'entreprise n'est validée que si le nom, le prénom et l'année/mois de naissance concordent strictement.
- **Calcul des surfaces :** éviter le double comptage si deux élus sont co-gérants d'une même SCI possédant une parcelle (afficher le bien sur la fiche des deux élus, mais ne le compter qu'une fois dans le total communal).

## 5. Exigences non-fonctionnelles et conformité (RGPD)

- Respect du cadre légal (RGPD / CNIL) :
  - la plateforme n'agrège que des données légalement publiées en Open Data (article L.300-2 du Code des relations entre le public et l'administration) ;
  - masquage strict du jour de naissance exact dans l'interface publique (n'afficher que l'année de naissance si nécessaire) ;
  - droit de rectification : formulaire de contact permettant à un élu de signaler une erreur d'homonymie ou une cession de parts non encore répercutée dans les bases de l'INPI.
- Stack technique recommandée :
  - **Data / backend :** Python (Pandas, GeoPandas, SQLAlchemy), PostgreSQL + extension spatiale PostGIS.
  - **Frontend :** Next.js ou Vue.js, Tailwind CSS, MapLibre GL JS (gratuit et open source).
  - **Hébergement :** serveur en Union Européenne (Scaleway ou OVH) pour la conformité RGPD.

## 6. Évolutions futures (post-MVP / V2)

- **Historique et transactions (DVF) :** croisement avec la base Demandes de Valeurs Foncières pour afficher le prix et la date d'achat des parcelles détenues par les SCI des élus.
- **Zonage urbanisme (GPU) :** superposition avec le Géoportail de l'Urbanisme pour voir si les terrains détenus sont en zone constructible (U/AU) ou agricole/naturelle (A/N).
- **Détection des holdings (bénéficiaires effectifs) :** remonter les chaînes de détention (niveau 2 : SCI détenue par une SAS elle-même dirigée par l'élu) via les données RBE de l'INPI.
- **Export CSV / PDF :** génération d'un rapport téléchargeable par commune.
