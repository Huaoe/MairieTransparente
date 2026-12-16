# Architecture expliquée — Transparence Locale

> Synthèse lisible pour décideur et équipe. La référence technique contraignante reste [`ARCHITECTURE-SPINE.md`](./ARCHITECTURE-SPINE.md); ce document explique les choix sans les remplacer.

## En une phrase

L'application est un **pipeline de données batch qui publie un modèle public figé et traçable**, puis un **site web en lecture seule** qui présente ce modèle sans recalculer les croisements à chaque visite.

## Pourquoi cette forme

Le produit manipule des données sensibles au regard des homonymes et de la réputation des personnes. La forme batch-first donne trois protections:

- **fiabilité:** les croisements incertains restent internes; le public ne voit que des liens strictement établis;
- **preuve:** chaque fait affiché garde sa source, sa date et l'identifiant du pipeline qui l'a publié;
- **performance et coût:** la carte et les fiches lisent des données déjà préparées au lieu d'interroger RNE, INPI, DGFiP ou le cadastre en direct.

## Le système en 5 blocs

```mermaid
flowchart LR
  A[Sources publiques\nRNE, INPI, DGFiP/MAJIC, Cadastre] --> B[Pipeline Python\nextract → normalize → match → enrich → publish]
  B --> C[(PostgreSQL/PostGIS\nstaging/core/public/ops)]
  C --> D[API publique Next.js\n/api/v1/*]
  D --> E[Interface web\nrecherche, synthèse, carte, fiches]
  E --> F[Tuiles cadastrales DINUM\nfond de carte externe]
```

1. **Pipeline Python** — télécharge, normalise, croise et publie les données. Il est rejouable: si une étape échoue, on la relance sans recréer de doublons.
2. **PostgreSQL/PostGIS** — base unique, organisée en zones: `staging` brut, `core` interne, `public` exposable, `ops` exploitation. Le web ne lit que `public`.
3. **API Next.js** — expose un contrat stable `/api/v1/*`; elle ne permet ni requête SQL libre ni accès aux données internes.
4. **Interface web** — recherche commune, synthèse, carte, liste et fiches élus; elle respecte les spines UX déjà validées.
5. **Carte** — le fond cadastral vient du service DINUM/OpenMapTiles; nous ne stockons et ne servons que les parcelles liées, ce qui évite de mirrorer tout le cadastre français au MVP.

## Choix structurants

### 1. Batch plutôt que calcul à la volée

Les sources externes ne sont jamais interrogées de façon synchrone par une visite utilisateur. Cela évite de dépendre de leur disponibilité, rend les résultats reproductibles et permet de contrôler les homonymes avant publication.

### 2. Matching strict plutôt que scoring public

Un lien élu-société n'est publié que si les éléments normalisés requis correspondent strictement. Les candidats incertains restent en audit interne. L'application ne produit ni score de risque ni accusation automatique.

### 3. PostgreSQL/PostGIS plutôt que fichiers statiques ou moteur cartographique maison complet

PostGIS sait stocker les parcelles liées et produire des tuiles vectorielles dynamiques. C'est suffisant au MVP: seules les géométries utiles sont chez nous. Le fond national complet reste externalisé.

### 4. Next.js/React/TypeScript plutôt qu'une séparation front/back lourde

Un seul runtime web sert les pages et l'API read-model. Cela réduit la surface d'exploitation et reste aligné avec l'écosystème attendu du projet. TypeScript est utilisé via le mode CLI supporté par Next.js 16.

### 5. VPS européen simple plutôt que plateforme managée immédiate

Le point de départ est un VPS Scaleway/OVH avec Docker: Caddy, web, PostgreSQL/PostGIS et job batch. Supabase ou une base managée européenne peut remplacer PostgreSQL si le budget et l'exploitation le justifient; cette substitution ne change pas les règles métier.

## Ce que l'utilisateur ne verra jamais

- les homonymes incertains ou non confirmés;
- le jour exact de naissance d'un élu;
- les données brutes internes ou les tables de travail;
- une édition directe des données publiées depuis le formulaire de rectification.

## Ce qui reste à trancher avant production

| Sujet | Pourquoi c'est ouvert | Quand trancher |
|---|---|---|
| Accès INPI/SFTP et champs dirigeants | détermine la faisabilité nationale du matching strict | avant la première passe France entière |
| Budget/provider exact | VPS simple vs base managée ou Supabase | avant le premier déploiement public |
| Dépendance DINUM | acceptable au MVP; un miroir PMTiles coûte plus cher | si indisponibilité, performance ou souveraineté devient bloquante |
| Cadence mensuelle vs trimestrielle | impacte fraîcheur et coût compute | après mesure de la première passe nationale |
| Revue et conservation des rectifications | données potentiellement personnelles, responsabilité humaine à nommer | avant mise en production |

## Conséquences pour le découpage BMAD

Les premiers épics devraient suivre le pipeline de valeur plutôt que les couches techniques:

1. ingestion et modèle de données sur Auray;
2. matching strict élu-société et audit interne;
3. enrichissement MAJIC/cadastre et publication du read model;
4. recherche commune, synthèse et liste élus;
5. carte et pop-ups parcelles;
6. méthodologie, preuves de source et rectification;
7. passage à l'échelle nationale et exploitation.

Cette architecture évite de construire d'abord une belle interface sur des données instables: elle sécurise d'abord la chaîne de preuve, puis expose progressivement les surfaces utilisateurs.
