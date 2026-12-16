---
stepsCompleted:
  - step-01-validate-prerequisites
  - step-02-design-epics
  - step-03-create-stories
  - step-04-final-validation
inputDocuments:
  - prd-transparence-locale.md
  - ../specs/spec-transparence-locale/SPEC.md
  - ../specs/spec-transparence-locale/donnees-et-pipeline.md
  - ../specs/spec-transparence-locale/parcours-et-personas.md
  - ../specs/spec-transparence-locale/conformite-rgpd.md
  - ../specs/spec-transparence-locale/evolutions-post-mvp.md
  - architecture/architecture-MairieTransparente-2026-12-16/ARCHITECTURE-SPINE.md
  - ux-designs/ux-MairieTransparente-2026-12-16/DESIGN.md
  - ux-designs/ux-MairieTransparente-2026-12-16/EXPERIENCE.md
---

# MairieTransparente - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for MairieTransparente, decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR1: L'utilisateur peut rechercher une commune par nom ou code postal avec autocomplétion et ouvrir sa fiche communale.

FR2: La fiche communale affiche le nombre total d'élus, le nombre d'élus avec au moins un mandat privé, le nombre de sociétés/SCI liées et la surface foncière cumulée identifiée sans double comptage.

FR3: La commune possède une carte interactive vectorielle avec limites communales, fond cadastral et parcelles/locaux détenus par des sociétés liées aux élus.

FR4: L'utilisateur peut filtrer la carte et les données par élu, forme juridique de société et périmètre géographique commune/EPCI/département.

FR5: Le clic sur une parcelle liée ouvre une pop-up contenant référence cadastrale, adresse, superficie, nature du bien, société propriétaire, SIREN, élu lié et rôle de l'élu.

FR6: L'utilisateur peut parcourir une liste d'élus triable par nombre de sociétés, nombre de parcelles ou surface totale.

FR7: La fiche élu affiche identité, fonction municipale, date de début de mandat et informations sociétaires publiques.

FR8: La fiche élu liste pour chaque société la dénomination, le SIREN, le code NAF, le rôle de l'élu, la date de prise de fonction et le statut active/radiée lorsque disponible.

FR9: Chaque bien rattaché à une société peut être affiché dans la fiche élu avec un bouton « Zoomer sur la carte ».

FR10: L'interface affiche en permanence l'avertissement méthodologique : seuls les biens détenus via personnes morales sont couverts, hors EURL/SASU, jamais les biens en nom propre.

FR11: L'interface affiche les dates de mise à jour ou d'extraction des sources RNE, INPI/Annuaire des Entreprises, DGFiP/MAJIC et Cadastre.

FR12: Un élu ou utilisateur peut signaler une erreur d'homonymie, une cession non répercutée, une donnée obsolète ou une demande de vérification via un formulaire de rectification.

FR13: Le pipeline batch ingère les sources RNE, INPI/Annuaire des Entreprises, MAJIC/DGFiP et Cadastre selon une cadence mensuelle ou trimestrielle configurable.

FR14: Le pipeline crée un lien élu-société uniquement sur concordance stricte du nom normalisé, du prénom normalisé, du mois et de l'année de naissance.

FR15: Le pipeline joint les sociétés aux biens des personnes morales par SIREN et les parcelles aux géométries cadastrales par IDU.

FR16: Le pipeline charge les entités, relations, géométries liées, index spatiaux et métadonnées de provenance dans PostgreSQL/PostGIS.

FR17: Les routes communales et fiches élus sont partageables par liens profonds et restaurent la commune, la sélection et les filtres essentiels lorsque possible.

FR18: La fiche élu distingue visuellement et textuellement les sociétés actives des sociétés radiées.

FR19: La carte conserve le contexte élu lorsque l'utilisateur zoome depuis une fiche vers une parcelle.

FR20: Le formulaire de rectification préremplit commune, élu, société ou parcelle lorsque le contexte est disponible et confirme l'enregistrement sans publication automatique.

### NonFunctional Requirements

NFR1: La carte et les données d'une commune de référence chargent en moins de 2 secondes dans les conditions cibles du MVP.

NFR2: La couverture cible est 100 % des communes françaises disponibles dans le RNE, France métropolitaine et DROM, avec Auray (56007) comme pilote.

NFR3: Aucun homonyme incertain ne doit être affiché publiquement comme lien élu-société avéré.

NFR4: La plateforme n'agrège que des données légalement publiées en Open Data officielles.

NFR5: Le jour exact et le mois de naissance ne sont jamais exposés publiquement ; le modèle public expose au maximum l'année.

NFR6: L'hébergement et les traitements restent dans l'Union Européenne.

NFR7: Chaque fait publié conserve sa lignée : `pipeline_run_id`, `source_key`, date de publication ou extraction source.

NFR8: Le pipeline est idempotent et rejouable par étape sans créer de doublons.

NFR9: L'application web lit uniquement le schéma `public` et n'expose ni SQL arbitraire ni accès direct base au navigateur.

NFR10: Les surfaces communales sont dédupliquées par parcelle même lorsque plusieurs élus ou sociétés sont liés à la même parcelle.

NFR11: L'interface publique respecte WCAG 2.2 AA.

NFR12: Les attributions OpenStreetMap/contributors, OpenMapTiles/DINUM et Cadastre restent visibles conformément aux licences.

NFR13: Les secrets restent hors du dépôt et la configuration passe par variables d'environnement.

NFR14: La base est sauvegardée quotidiennement hors conteneur avec rétention initiale de 30 jours.

NFR15: Le runtime expose un healthcheck web et le pipeline écrit l'état de chaque run dans `pipeline_runs`.

NFR16: L'expérience reste factuelle et non accusatoire : aucun score de risque, leaderboard de suspicion ou verdict automatisé.

### Additional Requirements

- Le runtime web ne fait aucun appel synchrone aux sources RNE/INPI/DGFiP/Cadastre ; toute donnée affichée provient d'une publication de pipeline.
- PostgreSQL/PostGIS est organisé en `staging`, `core`, `public` et `ops` ; seul le pipeline écrit dans `staging/core/public`, le web ne lit que `public` et n'écrit que dans `ops.rectification_requests`.
- L'API publique est versionnée `/api/v1/*`, adossée à des vues `public.*`, avec réponses listes `{ items, meta }`, erreurs `{ error: { code, message, details? } }`, pagination ou bornes.
- Les identifiants et formats techniques respectent `code_insee` texte 5 caractères, `siren` texte 9 chiffres, `idu` cadastral texte et dates ISO 8601 UTC.
- Le fond cadastral utilise les tuiles DINUM/OpenMapTiles ; seules les géométries des parcelles liées sont stockées et servies en overlay MVT PostGIS indexé.
- La couche MVT overlay conserve au minimum `idu`, `siren`, `commune_insee` et l'identifiant de version du run.
- Les candidats de matching incertains partent en audit interne sans publication publique.
- Le formulaire de rectification est insert-only, soumis à honeypot et rate limit IP ; aucune donnée publiée ne change sans revue humaine et nouvelle révision/pipeline.
- Les migrations PostgreSQL/PostGIS sont Alembic, versionnées forward-only ; web et pipeline vérifient la version de schéma au démarrage.
- Le web utilise postgres.js avec requêtes SQL paramétrées ; aucun ORM web au MVP.
- Les étapes pipeline sont `extract`, `normalize`, `match`, `enrich`, `publish`, avec clés naturelles et index/contraintes d'unicité adaptés.
- L'exploitation MVP initiale est composée de conteneurs Docker sur VPS européen : Caddy, Next.js, worker/cron ETL, PostgreSQL/PostGIS.
- Les logs sont structurés JSON avec `pipeline_run_id` ; aucune authentification utilisateur n'est requise au MVP.
- Les réponses liste/synthèse utilisent un cache court côté serveur et les tuiles overlay un cache lié au `pipeline_run_id`.
- Les versions de stack de référence sont Node.js 26.15.0, Next.js 16.5.2, React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, MapLibre GL JS 6.22.0, Python 3.14.11, pandas 3.1.2, GeoPandas 1.2.1, SQLAlchemy 2.1.10, Alembic 1.20.1, PostgreSQL 17.12, PostGIS 3.7.0, postgres.js 4.3.0 et Caddy 2.11.9.

### UX Design Requirements

UX-DR1: Implémenter les tokens couleur `surface-base`, surfaces, inks, border, primary teal, accent amber, info, warning et danger définis dans `DESIGN.md`.

UX-DR2: Implémenter les couleurs carte `map-parcel-linked`, `map-parcel-selected` et `map-parcel-muted` avec légende texte, sans rouge accusatoire.

UX-DR3: Implémenter la typographie Public Sans avec styles `display`, `title`, `section`, `body`, `body-strong`, `meta`, `data` et chiffres tabulaires pour données/SIREN/références.

UX-DR4: Implémenter l'échelle d'espacement 4/8/12/16/24/32/48 px, rayons `sm/md/lg/full` et marges responsive définies.

UX-DR5: Implémenter les composants `button-primary`, `button-secondary`, `card-synthesis`, `warning-banner` et `filter-chip` selon les tokens validés.

UX-DR6: La recherche commune affiche nom, code postal et département dans les suggestions, démarre après 2 caractères, accepte clavier complet et ouvre la commune à Entrée ou clic.

UX-DR7: Les indicateurs communaux utilisent valeur `data` + libellé `meta`, exposent un lien ou info-bulle « méthode » et ne ressemblent jamais à des scores de risque.

UX-DR8: La carte applique zoom/pan MapLibre, couches communales/cadastrales, styles parcelles liées/sélectionnées/muettes et filtres sans rechargement de page.

UX-DR9: La pop-up parcelle est un dialogue accessible avec contenu hiérarchisé, fermeture par `Esc`, croix et clic extérieur, focus initial et retour au déclencheur.

UX-DR10: Les filtres élu, forme juridique et périmètre sont combinables, avec état actif textuel et chips actifs/inactifs conformes.

UX-DR11: La liste élus est compacte, expose nom, fonction, nombre de sociétés et biens, et utilise de vrais boutons de tri avec état aria.

UX-DR12: Le bouton « Zoomer sur la carte » centre la parcelle, ouvre sa pop-up, conserve le contexte élu et bascule d'abord vers la carte sur mobile.

UX-DR13: Le bandeau méthodologique est visible par défaut, réductible mais jamais définitivement supprimé, et reste accessible depuis la méthodologie.

UX-DR14: Les liens de source utilisent la couleur info, soulignement au survol/focus et affichent toujours une date de mise à jour.

UX-DR15: Les états de chargement combinent skeleton des indicateurs et tuiles progressives ; erreurs carte et erreurs tabulaires sont indépendantes avec action « Réessayer ».

UX-DR16: Les états vides couvrent recherche sans résultat, commune sans lien identifié et filtre sans parcelle avec formulations neutres et possibilité de réinitialisation.

UX-DR17: Les liens profonds restaurent commune, filtres essentiels et sélection ; un identifiant disparu retourne à la commune avec message de lien obsolète.

UX-DR18: Le layout respecte les breakpoints `≥1024px` carte+panneau simultanés, `768–1023px` panneau réductible, `<768px` carte d'abord avec onglets ou feuille inférieure.

UX-DR19: Les primitives clavier incluent `/` vers recherche, `Esc` pour fermer, `Tab` dans l'ordre visuel, flèches éventuelles dans la liste et boutons zoom `+`/`−`.

UX-DR20: La carte possède un résumé texte accessible avec nombre de parcelles visibles, filtres actifs, commune et périmètre ; chaque parcelle interactive a un équivalent listé accessible.

UX-DR21: Les changements de filtres annoncent le nombre de résultats via `aria-live` discret.

UX-DR22: Les cibles tactiles font au minimum 44×44 px, les icônes décoratives sont ignorées, les icônes porteuses de sens ont un label texte, et `prefers-reduced-motion` désactive les animations non essentielles.

UX-DR23: La microcopy utilise des formulations factuelles (« lié à », « détenu par », « Signaler une erreur ou une donnée obsolète ») et proscrit « suspect », « exposé », « révélé », « risque », « alerte » ou verdict implicite.

UX-DR24: Le formulaire de rectification demande type d'erreur, commune, élu/société/parcelle concerné, description et source optionnelle ; il confirme l'enregistrement pour vérification sans promesse de retrait immédiat.

UX-DR25: Les anti-patterns MVP sont exclus : scroll infini, classement par niveau de risque, animation de révélation spectaculaire, heatmap accusatoire, notifications, dark patterns de compte et modales empilées.

### FR Coverage Map

FR1: Epic 1 - Recherche et ouverture de la commune pilote
FR2: Epic 1 - Synthèse communale dédupliquée
FR3: Epic 2 - Carte interactive des parcelles liées
FR4: Epic 2 - Filtres élu, forme juridique et périmètre
FR5: Epic 2 - Pop-up parcelle de preuve
FR6: Epic 3 - Liste d'élus triable
FR7: Epic 3 - Identité et fonction municipale dans la fiche élu
FR8: Epic 3 - Sociétés détaillées de l'élu
FR9: Epic 3 - Zoom depuis un bien vers la carte
FR10: Epic 1 - Avertissement méthodologique permanent
FR11: Epic 1 - Dates de sources visibles
FR12: Epic 4 - Formulaire de rectification
FR13: Epic 5 - Pipeline batch cadencé et industrialisé
FR14: Epic 1 - Matching strict élu-dirigeant
FR15: Epic 2 - Jointures SIREN-biens et IDU-géométries
FR16: Epic 5 - Chargement PostgreSQL/PostGIS complet et indexé
FR17: Epic 3 - Liens profonds partageables
FR18: Epic 3 - Distinction sociétés actives/radiées
FR19: Epic 3 - Conservation du contexte élu au zoom carte
FR20: Epic 4 - Rectification préremplie et confirmation sans publication

## Epic List

### Epic 1: Pilote Auray vérifiable
Un utilisateur peut rechercher Auray, ouvrir sa fiche et voir une synthèse communale fiable, datée et encadrée par la méthodologie, alimentée par un premier pipeline bout-en-bout.
**FRs covered:** FR1, FR2, FR10, FR11, FR14

### Epic 2: Explorer la carte des liens
Un utilisateur peut visualiser les parcelles et locaux liés sur une carte interactive, filtrer l'exploration et comprendre chaque relation depuis une pop-up de preuve.
**FRs covered:** FR3, FR4, FR5, FR15

### Epic 3: Vérifier élus, sociétés et biens
Un utilisateur peut parcourir les élus, leurs sociétés et leurs biens, distinguer les statuts, naviguer vers la carte et partager des liens profonds vérifiables.
**FRs covered:** FR6, FR7, FR8, FR9, FR17, FR18, FR19

### Epic 4: Signaler sans corriger publiquement
Un utilisateur concerné peut déposer une rectification contextualisée dans une file isolée, avec une expérience accessible et des états clairs, sans mutation automatique des données publiées.
**FRs covered:** FR12, FR20

### Epic 5: Passer à l'échelle nationale et exploiter
Un utilisateur peut consulter les communes de France métropolitaine et des DROM grâce à un batch industrialisé, rejouable par département, et une exploitation minimale européenne fiable.
**FRs covered:** FR13, FR16

## Epic 1: Pilote Auray vérifiable

Un utilisateur peut rechercher Auray, ouvrir sa fiche et voir une synthèse communale fiable, datée et encadrée par la méthodologie, alimentée par un premier pipeline bout-en-bout.

### Story 1.1: Socle local reproductible

**Requirements:** NFR7, NFR8, NFR9, NFR13, NFR15; exigences architecture AD-1, AD-2, AD-9, AD-10, AD-11

As a project team,
I want a reproducible web, pipeline and database foundation,
So that every subsequent user feature is built on the same architecture substrate.

**Acceptance Criteria:**

**Given** a clean checkout with only documented environment variables configured
**When** dependencies are installed, Docker Compose starts, Alembic migrations run, the web app builds and the pipeline CLI is invoked with `--help`
**Then** PostgreSQL/PostGIS exposes `staging`, `core`, `public` and `ops`, the web healthcheck returns OK and the CLI lists `extract`, `normalize`, `match`, `enrich`, `publish`
**And** web and pipeline refuse to start when the applied schema version does not match the expected Alembic version

**Given** the initialized repository
**When** configuration and documentation are inspected
**Then** no secret is committed and local setup uses environment variables or `.env` files excluded from git
**And** migrations are forward-only files under `db/migrations`

### Story 1.2: Recherche de commune publique

**Requirements:** FR1; NFR1, NFR2; UX-DR6, UX-DR16, UX-DR19

As a citizen,
I want to find a French commune by name or postal code,
So that I can open its local transparency page.

**Acceptance Criteria:**

**Given** the official commune reference is available as a batch input
**When** the commune pipeline step runs
**Then** `public.communes` contains commune name, `code_insee`, postal codes, department, EPCI where available and source lineage
**And** Auray is present with `code_insee` `56007` and postal code `56400`

**Given** the home page is open
**When** the user types `Au`, selects a suggestion with keyboard or pointer, or searches `56400`
**Then** suggestions appear after 2 characters with commune name, postal code and department, and selection opens `/commune/56007`
**And** the browser calls only the first-party `/api/v1/communes/search` endpoint, never geo.api.gouv.fr or another external source directly

**Given** a search with no matching commune
**When** results return empty
**Then** the user sees the neutral no-result message and remains on the search page

### Story 1.3: Élus RNE d'Auray traçables

**Requirements:** FR2, FR14; NFR3, NFR5, NFR7, NFR8

As a project team,
I want Auray municipal officials ingested with source lineage,
So that public indicators rest on reproducible official data.

**Acceptance Criteria:**

**Given** the RNE extract containing Auray
**When** `extract`, `normalize` and `publish` run for the Auray pilot twice with the same logical run inputs
**Then** raw snapshots are recorded, normalized officials and mandates are written to `core`, public-safe rows are published and a second run creates no duplicate official or mandate
**And** every published row carries `pipeline_run_id`, `source_key` and source extraction or publication date

**Given** an elected official row containing a complete birth date
**When** data moves from `staging`/`core` to `public`
**Then** the exact day and month never enter `public`, while `birth_year` may be exposed when needed
**And** direct inspection of public views confirms no `birth_date` or birth month field exists there

### Story 1.4: Liens élu-dirigeant stricts

**Requirements:** FR14; NFR3, NFR5, NFR7

As a citizen,
I want only strictly established official-company links to be shown,
So that homonyms are not presented as fact.

**Acceptance Criteria:**

**Given** normalized Auray officials and batch-extracted company officer candidates
**When** the `match` step runs
**Then** `core.official_company_link` is created only when normalized last name, normalized first name, birth month and birth year all match exactly
**And** each accepted link carries its provenance and matching rule version

**Given** a fixture containing two people with the same normalized name and first name but different birth months
**When** the `match` step runs
**Then** no public link is created for the mismatched candidate and the candidate is written only to internal audit metadata
**And** no public view or API response exposes the uncertain candidate

**Given** a candidate missing birth month or year in the company source
**When** the `match` step evaluates it
**Then** it is rejected as uncertain rather than matched probabilistically

### Story 1.5: Biens MAJIC liés et surfaces dédupliquées

**Requirements:** FR2; NFR7, NFR8, NFR10

As a citizen,
I want company-owned properties in Auray linked without double counting,
So that the communal synthesis reflects reality as accurately as the sources allow.

**Acceptance Criteria:**

**Given** accepted official-company links and the Morbihan MAJIC files for moral persons
**When** the `enrich` and `publish` steps run
**Then** property rights are linked by exact `siren` with cadastral reference, address when present, surface, property nature, right type and source lineage
**And** rows without an exact SIREN match remain outside the public read model

**Given** one parcel owned by a company linked to two different elected officials
**When** communal surface aggregation is computed
**Then** the parcel can appear in each official relation list but its surface is counted once in the communal total

**Given** the same logical MAJIC input is replayed
**When** the pipeline runs again
**Then** no duplicate property right or parcel aggregation row is created

### Story 1.6: Fiche Auray avec synthèse et méthode

**Requirements:** FR1, FR2, FR10, FR11; NFR1, NFR16; UX-DR1, UX-DR2, UX-DR3, UX-DR4, UX-DR5, UX-DR7, UX-DR13, UX-DR14, UX-DR15, UX-DR16, UX-DR18, UX-DR23

As a citizen,
I want a commune page showing key indicators, methodological limits and source freshness,
So that I can understand what the data says and does not say.

**Acceptance Criteria:**

**Given** pilot data has been published
**When** `/api/v1/communes/56007/summary` is called
**Then** it returns total officials, officials with at least one private mandate, linked companies count, deduplicated surface, source dates and lineage metadata in the documented envelope
**And** errors use `{ error: { code, message, details? } }` without exposing internals

**Given** `/commune/56007` is opened
**When** data loads successfully
**Then** the page displays the four indicators, the permanent methodological banner, links to methodology and visibly dated RNE/INPI/DGFiP source metadata
**And** the interface uses the validated color, typography, spacing, card, banner and filter primitives without red accusatory styling or suspicion vocabulary

**Given** a fixture commune with no identified link
**When** its commune page is opened
**Then** it shows the neutral empty state explaining that absence of an identified link does not mean absence of patrimony
**And** loading, partial data error and retry states do not block unrelated content


## Epic 2: Explorer la carte des liens

Un utilisateur peut visualiser les parcelles et locaux liés sur une carte interactive, filtrer l'exploration et comprendre chaque relation depuis une pop-up de preuve.

### Story 2.1: Géométries des seules parcelles liées

**Requirements:** FR15; NFR7, NFR8; exigence architecture AD-6

As a project team,
I want only the geometries of linked parcels to be ingested and indexed,
So that the product can map relevant properties without mirroring the entire French cadastre.

**Acceptance Criteria:**

**Given** published property rights containing cadastral `idu` values and the Cadastre Etalab geometry source
**When** the geometry enrichment step runs
**Then** only geometries for referenced linked `idu` values are stored with spatial type, CRS metadata, commune reference and source lineage
**And** no full-department or full-France cadastre mirror is created in the application database

**Given** a linked `idu` missing from the geometry source or having invalid geometry
**When** enrichment runs
**Then** the issue is recorded in internal audit without blocking the other valid geometries
**And** the public model does not invent or approximate the missing geometry

**Given** the same geometry input is replayed
**When** the pipeline runs again
**Then** geometries are upserted by natural key without duplicates and spatial indexes remain present

### Story 2.2: Overlay MVT et API parcelle

**Requirements:** FR3, FR5, FR15; NFR1, NFR7, NFR9, NFR13; exigences architecture AD-5, AD-6

As a citizen,
I want linked parcels served efficiently to the map,
So that I can explore them without waiting for large cadastral downloads.

**Acceptance Criteria:**

**Given** linked parcel geometries are published
**When** the MVT overlay endpoint is requested for a tile intersecting those geometries
**Then** it returns a vector tile containing only linked parcel geometries with at least `idu`, `siren`, `commune_insee` and the publication run version
**And** no field from `staging` or restricted birth/audit data is present in the tile payload

**Given** repeated tile requests for the same publication run
**When** cache headers are inspected
**Then** tiles are cacheable by `pipeline_run_id` and become naturally invalid after a new publication

**Given** a linked parcel identifier
**When** the parcel detail endpoint is called
**Then** it returns cadastral reference, address when available, surface, nature, owning company, SIREN, linked official, role and source dates in the documented API envelope
**And** unknown identifiers return the standard error envelope without exposing database details

### Story 2.3: Carte communale interactive

**Requirements:** FR3; NFR1, NFR12, NFR16; UX-DR2, UX-DR8, UX-DR15

As a citizen,
I want an interactive communal map with linked parcels clearly distinguished,
So that I can locate the properties described by the public data.

**Acceptance Criteria:**

**Given** `/commune/[insee]` has linked parcel data
**When** the dashboard loads
**Then** MapLibre displays the DINUM/OpenMapTiles cadastral base, communal context and the linked-parcels overlay using the validated linked/selected/muted colors
**And** required OpenStreetMap, OpenMapTiles/DINUM and Cadastre attributions remain visible

**Given** the reference commune and expected network conditions
**When** map rendering is measured
**Then** the communal map and linked overlay become usable within the MVP target of under 2 seconds or the story documents the measured bottleneck and the exact failing budget

**Given** the overlay or base tiles fail while tabular data succeeds
**When** the error occurs
**Then** the map area shows an error with a retry action while indicators, methodology and any available list remain usable

### Story 2.4: Pop-up parcelle vérifiable

**Requirements:** FR5; NFR11, NFR16; UX-DR3, UX-DR9, UX-DR19

As a citizen,
I want to click a linked parcel and see why it is connected to an elected official,
So that I can verify the relationship instead of trusting a color alone.

**Acceptance Criteria:**

**Given** the communal map displays linked parcels
**When** the user clicks or activates a parcel
**Then** a pop-up shows cadastral reference, address when available, surface, property nature, company name, SIREN, linked official and the official's role
**And** SIREN and cadastral references use the validated data typography

**Given** the pop-up is open
**When** the user presses `Esc`, clicks the close control or clicks outside
**Then** the dialog closes and focus returns to the triggering parcel or control
**And** the dialog has an accessible role, title and initial focus

**Given** several officials are linked to the same parcel
**When** the pop-up opens
**Then** each relationship is listed factually without merging them into an ambiguous ownership claim

### Story 2.5: Filtres et états accessibles de la carte

**Requirements:** FR4; NFR11, NFR16; UX-DR8, UX-DR10, UX-DR15, UX-DR16, UX-DR17, UX-DR18, UX-DR20, UX-DR21

As a citizen,
I want to filter the map by official, company type and geographic scope,
So that I can answer a specific local question without losing context.

**Acceptance Criteria:**

**Given** the communal dashboard is open
**When** the user combines official, legal-form and commune/EPCI/department scope filters
**Then** the map overlay, visible parcel count and related data update without a full page reload
**And** active filters are represented textually, not by color alone

**Given** filters are applied
**When** the result count changes
**Then** an `aria-live` region announces the number of visible linked parcels and the accessible map summary states commune, scope and active filters
**And** every interactive parcel has a listed or otherwise accessible equivalent

**Given** a filter combination with no matching parcel
**When** results are empty
**Then** the interface displays a neutral empty state and a way to reset filters

**Given** filters and a selected parcel are present in a shareable URL
**When** the link is opened in a new browser session
**Then** commune, essential filters and selection are restored when their identifiers still exist
**And** obsolete identifiers return to the commune with the documented obsolete-link message


## Epic 3: Vérifier élus, sociétés et biens

Un utilisateur peut parcourir les élus, leurs sociétés et leurs biens, distinguer les statuts, naviguer vers la carte et partager des liens profonds vérifiables.

### Story 3.1: Read model et API des élus

**Requirements:** FR6, FR7; NFR3, NFR5, NFR7, NFR9, NFR10

As a citizen,
I want reliable official list and detail endpoints,
So that the interface can sort and present elected officials without exposing restricted data.

**Acceptance Criteria:**

**Given** published pilot data
**When** `/api/v1/communes/56007/officials` is called with each supported sort
**Then** it can sort officials by linked company count, parcel count and deduplicated surface, with pagination or explicit bounds in the documented list envelope
**And** response metadata includes source dates and publication lineage

**Given** several officials linked to the same parcel
**When** surface-based sorting is computed
**Then** each official relation can reference the parcel but communal and aggregate surfaces remain deduplicated by parcel

**Given** any official list or detail response
**When** its fields are inspected
**Then** it contains no exact birth day, birth month, uncertain-match candidate or internal audit field
**And** `birth_year` is the most precise birth information exposed when present

### Story 3.2: Panneau liste élus

**Requirements:** FR6; NFR11, NFR16; UX-DR11, UX-DR18, UX-DR19

As a citizen,
I want a compact sortable list of municipal officials,
So that I can choose which public relationships to inspect.

**Acceptance Criteria:**

**Given** the communal dashboard is open
**When** the officials panel renders
**Then** each row shows official name, municipal function, linked company count and linked property count using the validated compact list design
**And** no red badge, risk score, ranking podium or suspicion wording is shown

**Given** the list is visible
**When** the user activates sort controls for companies, parcels or surface
**Then** the order updates without full page reload and each sort control is a real button exposing its state to assistive technology
**And** keyboard navigation follows the documented visual order

**Given** mobile or tablet breakpoints
**When** the dashboard is rendered below desktop width
**Then** the officials panel follows the validated tab, bottom-sheet or collapsible behavior without hiding access to the map

### Story 3.3: Fiche élu vérifiable

**Requirements:** FR7, FR8, FR18; NFR3, NFR5, NFR7, NFR16; UX-DR14, UX-DR23

As a citizen or journalist,
I want a detailed official page or panel,
So that I can verify municipal mandates, company roles and source freshness in one place.

**Acceptance Criteria:**

**Given** an official with linked companies
**When** `/commune/[insee]/elus/[id]` or the equivalent validated route is opened
**Then** municipal identity/function and company relationships are visually separated, with company denomination, SIREN, NAF code, official role, start date and active/struck-off status when available
**And** source dates are visible near the corresponding data

**Given** a company with missing optional NAF, start date or status
**When** the detail renders
**Then** the missing field is shown as unavailable rather than invented or left ambiguous

**Given** a struck-off company
**When** it appears in the detail
**Then** its status is explicit in text and visually distinguishable without using color alone

**Given** any official detail response or page
**When** personal data is inspected
**Then** no exact birth date or birth month is exposed and no wording claims direct personal ownership of company-held property

### Story 3.4: Biens, zoom et liens profonds

**Requirements:** FR9, FR17, FR19; UX-DR12, UX-DR17, UX-DR18

As a journalist,
I want to move from an official's company property to its map position and share that exact context,
So that I can verify and reference the same relationship later.

**Acceptance Criteria:**

**Given** an official detail lists properties by company
**When** the user activates « Zoomer sur la carte » for one property
**Then** the map centers on the corresponding parcel, opens its pop-up and preserves the official context used to navigate
**And** on mobile the interface first switches to the map before opening the parcel pop-up

**Given** a property cannot be located because its geometry is unavailable
**When** the zoom action is used
**Then** the interface explains that no linked geometry is available instead of panning to an arbitrary location

**Given** a shared deep link to a commune, official, parcel selection or essential filters
**When** the link is opened in a new session and identifiers still exist
**Then** the same commune, official context, selection and filters are restored as far as the current publication permits

**Given** an identifier no longer exists after a data refresh
**When** the deep link is opened
**Then** the user returns to the current commune with the documented obsolete-link message rather than a blank page or wrong parcel


## Epic 4: Signaler sans corriger publiquement

Un utilisateur concerné peut déposer une rectification contextualisée dans une file isolée, avec une expérience accessible et des états clairs, sans mutation automatique des données publiées.

### Story 4.1: File de rectification isolée et sécurisée

**Requirements:** FR12; NFR9, NFR13; exigence architecture AD-8

As an affected elected official,
I want my correction request to be recorded safely,
So that it can be reviewed without altering public data automatically.

**Acceptance Criteria:**

**Given** a valid rectification payload with context and description
**When** it is submitted to the rectification endpoint
**Then** exactly one row is inserted into `ops.rectification_requests` with context, description, optional references, submission metadata and no write to `staging`, `core` or `public`
**And** the response confirms receipt without exposing internal review data

**Given** malformed, missing or malicious input
**When** the endpoint validates it
**Then** invalid fields are rejected with the standard error envelope and unsafe content is stored only escaped or rejected before persistence
**And** SQL injection-like input cannot reach raw SQL because queries are parameterized

**Given** repeated submissions from the same IP or a filled honeypot field
**When** abuse controls trigger
**Then** the endpoint rate-limits or discards the abuse path without affecting legitimate previously stored requests

### Story 4.2: Formulaire de signalement contextualisé

**Requirements:** FR12, FR20; NFR11; UX-DR24

As an affected elected official,
I want a guided correction form prefilled with the relevant context,
So that I can report an error precisely without understanding the database model.

**Acceptance Criteria:**

**Given** the user opens rectification from a commune, official, company or parcel context
**When** the form renders
**Then** available context fields are prefilled and the form asks error type, commune, concerned official/company/parcel, description and optional source or justification
**And** labels and help text use the validated neutral formulation « Signaler une erreur ou une donnée obsolète »

**Given** no source or justification is available
**When** the user submits a sufficiently detailed description
**Then** submission remains possible and the interface explains that verification may take longer
**And** the form does not invent a required document requirement absent from the MVP contract

**Given** the form is used with keyboard or screen reader
**When** fields, errors and required states are navigated
**Then** labels, focus order and error associations remain accessible

### Story 4.3: Confirmation et erreurs sans promesse automatique

**Requirements:** FR20; NFR11, NFR16; UX-DR24, UX-DR25

As an affected elected official,
I want clear feedback after submitting a correction request,
So that I understand it is recorded for review rather than instantly published or removed.

**Acceptance Criteria:**

**Given** a valid submission succeeds
**When** confirmation renders
**Then** it states that the request is recorded for verification and does not promise immediate removal or correction
**And** no public page changes as a direct consequence of the submission

**Given** submission fails because of network or server error
**When** the error state renders
**Then** user-entered content is preserved where possible and a retry path is offered
**And** focus is moved to the error or confirmation in an accessible way without stacked modals

**Given** a user tries to submit the same form twice accidentally
**When** the second submit is attempted before the first completes
**Then** duplicate client-side submission is prevented or safely ignored

### Story 4.4: Méthodologie & sources complète

**Requirements:** FR10, FR11; NFR3, NFR4, NFR5, NFR16; UX-DR13, UX-DR14, UX-DR18, UX-DR23

As a citizen or journalist,
I want a complete methodology page,
So that I can understand data sources, matching rules, exclusions and rectification rights before trusting the interface.

**Acceptance Criteria:**

**Given** the methodology page is opened from the banner, footer or commune page
**When** it renders
**Then** it explains the batch pipeline, RNE/commune reference/INPI/MAJIC/Cadastre sources, strict matching rule, exclusion of uncertain homonyms, moral-person scope, EURL/SASU exclusion and absence of personal-name properties
**And** source update dates and links back to the commune context are visible where applicable

**Given** the page discusses uncertain matches
**When** content is inspected
**Then** it explains that they remain internal without displaying names or examples of near matches publicly
**And** no wording implies automated proof of conflict of interest

**Given** mobile and desktop viewports
**When** the methodology page renders
**Then** the content remains readable with the validated typography, spacing and accessible link/focus styles

### Story 4.5: Audit accessibilité et neutralité transverse

**Requirements:** NFR11, NFR16; UX-DR1 à UX-DR25 en validation transverse, notamment UX-DR19, UX-DR20, UX-DR21, UX-DR22, UX-DR23, UX-DR25

As a user with diverse accessibility needs,
I want the whole public product to meet the validated accessibility and neutrality floor,
So that I can use it without the interface adding barriers or accusatory framing.

**Acceptance Criteria:**

**Given** all public surfaces of the pilot are implemented
**When** keyboard-only navigation is exercised across home, commune dashboard, map, pop-up, officials, methodology and rectification
**Then** every action is reachable, visible focus is preserved, `Esc` behaves as specified and no keyboard trap exists

**Given** automated and manual accessibility checks run on the pilot surfaces
**When** contrast, labels, target size, dialog semantics, `aria-live`, icon meaning and reduced motion are audited
**Then** WCAG 2.2 AA blockers identified in the story scope are fixed and documented exceptions are explicit

**Given** interface copy, colors and visualizations are reviewed
**When** compared against the UX anti-patterns
**Then** no risk score, suspicion leaderboard, accusatory heatmap, spectacular reveal animation, infinite scroll, account dark pattern or forbidden vocabulary is present


## Epic 5: Passer à l'échelle nationale et exploiter

Un utilisateur peut consulter les communes de France métropolitaine et des DROM grâce à un batch industrialisé, rejouable par département, et une exploitation minimale européenne fiable.

### Story 5.1: Accès bulk dirigeants et extracteur national

**Requirements:** FR13; NFR3, NFR4, NFR7

As a project team,
I want a confirmed national source channel for company officers,
So that strict matching can scale without weakening homonym protection.

**Acceptance Criteria:**

**Given** the national rollout is started
**When** available RNE/INPI bulk channels and controlled public alternatives are evaluated
**Then** the selected extractor documents exact fields, licensing/access conditions, update cadence, rate or volume limits and rejected alternatives
**And** the decision is recorded in project documentation before broad implementation

**Given** the selected source extract
**When** extractor contract tests run
**Then** they verify presence and typing of SIREN, denomination, role, normalized person name inputs, birth month and birth year for in-scope person directors
**And** missing birth month/year coverage is measured and reported rather than silently accepted

**Given** birth month/year is not accessible at national scale through the selected source
**When** the story reaches validation
**Then** national strict matching is marked blocked or limited explicitly instead of falling back to probabilistic matching

### Story 5.2: Couverture nationale communes et élus

**Requirements:** FR13; NFR2, NFR7, NFR8

As a citizen,
I want every supported French commune to be searchable,
So that the product is not limited to the Auray pilot.

**Acceptance Criteria:**

**Given** official commune reference and national RNE inputs
**When** the national extract/normalize/publish steps run
**Then** communes of metropolitan France and DROM are published with names, postal codes, department/EPCI data where available and officials are linked to their commune codes
**And** source lineage is preserved per batch partition

**Given** expected commune counts from the reference inputs
**When** coverage validation runs
**Then** 100% of in-scope RNE communes are represented or every exclusion is listed with a machine-readable reason
**And** duplicate `code_insee` or malformed five-character codes fail the run

**Given** a commune with no identified elected official in the current RNE snapshot
**When** it is published
**Then** it remains searchable with an explicit no-data state rather than disappearing from search

### Story 5.3: MAJIC national par département

**Requirements:** FR13, FR16; NFR7, NFR8

As a project team,
I want MAJIC ingestion partitioned by department,
So that national data can be processed and replayed without an all-or-nothing batch.

**Acceptance Criteria:**

**Given** the list of in-scope departments and their MAJIC files
**When** national ingestion runs
**Then** each department is processed as an independent partition with row counts, rejected-row counts, source snapshot and run metadata recorded
**And** missing or malformed department input fails that partition without silently corrupting others

**Given** a completed national run
**When** only the Morbihan partition is replayed with the same inputs
**Then** its rows are idempotently replaced or upserted without touching other departments and without duplicating property rights

**Given** national MAJIC rows are loaded
**When** validation queries run
**Then** SIREN format, cadastral identifiers, surface types and department/commune codes are checked with failures quarantined for audit rather than published

### Story 5.4: Matching et publication nationaux

**Requirements:** FR14, FR15, FR16; NFR3, NFR5, NFR7, NFR8, NFR10

As a citizen,
I want national results produced by the same strict rules as the pilot,
So that scaling does not reduce trustworthiness.

**Acceptance Criteria:**

**Given** national officials, officer candidates, company/property rows and linked geometries inputs
**When** matching and enrichment run in bounded batches
**Then** only strict matches enter `core.official_company_link` and all uncertain candidates are counted and stored for internal audit by batch partition
**And** batch progress can be inspected by `pipeline_run_id`

**Given** a failure after some batches but before publication
**When** the run is resumed or replayed
**Then** completed batch outputs are reused or idempotently rewritten and no partial batch overwrites the last valid public read model

**Given** all batches complete
**When** publication runs
**Then** the new public version becomes visible atomically or transactionally with run version metadata, while the previous valid version remains the fallback until publication succeeds

**Given** a sample of communes including Auray and several no-link communes
**When** post-publication checks run
**Then** counts, strict-match invariants, privacy fields and deduplicated surfaces match independently computed fixture expectations

### Story 5.5: Planification cadencée et reprise

**Requirements:** FR13; NFR8, NFR15; exigence architecture AD-9, AD-11

As a project operator,
I want the pipeline to run on a controlled cadence and resume safely,
So that data freshness does not depend on manual reruns.

**Acceptance Criteria:**

**Given** the deployment environment
**When** pipeline scheduling is configured
**Then** monthly or quarterly cadence can be selected by environment configuration without code changes and cron/systemd invokes the idempotent CLI rather than an orchestrator absent from the architecture
**And** concurrent runs are prevented or serialized safely

**Given** a run interrupted during `enrich`
**When** the CLI resume command is executed with the same `pipeline_run_id`
**Then** it resumes at the appropriate step/partition without duplicating facts or restarting completed partitions unnecessarily

**Given** any scheduled or manual run
**When** logs and database state are inspected
**Then** structured JSON logs include `pipeline_run_id` and `pipeline_runs` records step status, timestamps, counts and failure reason when present

### Story 5.6: Déploiement et exploitation MVP UE

**Requirements:** NFR1, NFR6, NFR13, NFR14, NFR15; exigences architecture AD-10, AD-11

As a project operator,
I want a minimal European production deployment with backup and health visibility,
So that the MVP can run reliably without premature managed-platform complexity.

**Acceptance Criteria:**

**Given** a fresh EU VPS or equivalent test environment
**When** production Compose is deployed
**Then** Caddy, Next.js web, pipeline scheduler/worker and PostgreSQL/PostGIS start with environment-driven configuration and TLS routing through Caddy
**And** web and pipeline refuse startup on schema-version mismatch

**Given** the deployed database contains rectification requests and published data
**When** the backup job runs
**Then** a daily PostgreSQL backup is written outside the database container with 30-day initial retention
**And** a restore rehearsal on a disposable environment proves the backup can be restored

**Given** the production service is running
**When** health and operations endpoints or checks are exercised
**Then** web healthcheck reports readiness and pipeline run state can be inspected without accessing restricted public data
**And** reference commune performance is measured against the under-2-second target with results and bottleneck documented

**Given** configuration files and deployment artifacts are reviewed
**When** secrets and environment handling are checked
**Then** no credential is committed and no secret is exposed to the browser bundle


