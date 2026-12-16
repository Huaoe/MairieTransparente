---
name: MairieTransparente
status: draft
sources:
  - ../../../planning-artifacts/prd-transparence-locale.md
  - ../../../specs/spec-transparence-locale/SPEC.md
updated: 2026-12-16
---

# MairieTransparente — Experience Spine

> Version initiale fast path. Les choix non confirmés par Thomas sont traités comme hypothèses de travail et devront être validés avant passage en `status: final`.

## Foundation

Application web responsive. Desktop d'abord pour l'exploration simultanée carte + liste ; mobile utilisable pour recherche, lecture et vérification rapide. UI supposée : Next.js/React, Tailwind CSS, composants type shadcn/ui, MapLibre GL. `DESIGN.md` est la référence d'identité visuelle ; cette spine définit le comportement.

Le produit n'est pas un outil d'accusation. Toute expérience qui transformerait un lien public en score, classement de culpabilité ou alerte rouge est hors contrat.

## Information Architecture

| Surface | Reached from | Purpose |
|---|---|---|
| Accueil / recherche | URL racine | Rechercher une commune par nom ou code postal, comprendre le périmètre en une phrase |
| Tableau de bord communal | Sélection commune | Consulter synthèse, carte, filtres, élus, sociétés et parcelles liées |
| Fiche élu | Ligne élu / lien depuis parcelle | Voir fonction municipale, sociétés liées, biens et sources |
| Méthodologie & sources | Lien permanent / footer | Expliquer pipeline, règles d'homonymie, limites, dates de mise à jour |
| Rectification / contact | Bandeau méthodologique, fiche élu, footer | Signaler erreur d'homonymie, donnée obsolète ou demande de vérification |

Navigation simple : pas de compte utilisateur au MVP, pas de dashboard général national, pas de flux social. Les routes doivent être partageables : `/commune/[insee]`, `/commune/[insee]/elus/[id]` ou équivalent.

→ Composition de référence à produire ultérieurement : `mockups/accueil.html`, `mockups/commune.html`, `mockups/fiche-elu.html`. En l'absence de mockup validé, cette spine et `DESIGN.md` priment.

## Voice and Tone

Microcopy. La voix est factuelle, précise et non accusatoire.

| Do | Don't |
|---|---|
| « Données publiques croisées le 12/2026. » | « Nous révélons les intérêts cachés. » |
| « Ce bien est détenu par une société liée à cet élu. » | « Cet élu possède ce bien. » |
| « Lien établi par concordance stricte nom, prénom, mois et année de naissance. » | « Lien confirmé » sans méthode |
| « Ce périmètre ne couvre pas les biens en nom propre. » | « Données exhaustives » |
| « Signaler une erreur ou une donnée obsolète. » | « Contester cette fiche » |

Les titres de surfaces restent neutres : « Commune », « Élus », « Sociétés », « Parcelles », « Sources ». Jamais « Risques », « Alertes » ou « Conflits ».

## Component Patterns

Comportemental. Les spécifications visuelles vivent dans `DESIGN.md.Components`.

| Component | Use | Behavioral rules |
|---|---|---|
| Recherche commune | Accueil | Autocomplétion après 2 caractères ; accepte nom et code postal ; clavier complet ; entrée ou clic ouvre la commune. |
| Indicateurs communaux | Dashboard | Valeurs dédupliquées ; chaque indicateur expose une info-bulle ou lien « méthode » ; aucun score. |
| Carte | Dashboard | Zoom/pan standard MapLibre ; couches communales et cadastrales ; clic parcelle ouvre pop-up ; filtres s'appliquent sans rechargement page. |
| Pop-up parcelle | Carte | Référence cadastrale, adresse, surface, nature, société/SIREN, élu/rôle, lien fiche élu. Fermeture par `Esc`, croix et clic extérieur. |
| Filtres | Dashboard + liste | Élu, forme juridique, périmètre géographique. Les filtres combinables indiquent leur état actif textuellement. |
| Liste élus | Dashboard | Tri par nombre de sociétés, parcelles ou surface. Les en-têtes de tri sont de vrais boutons avec état aria. |
| Fiche élu | Route ou panneau | Données municipales et sociétaires séparées. Chaque société liste rôle, SIREN, code NAF, date de prise de fonction et statut active/radiée. |
| Bouton « Zoomer sur la carte » | Fiche élu / société / bien | Centre la carte sur la parcelle et ouvre la pop-up correspondante. Sur mobile, bascule d'abord vers la carte. |
| Bandeau méthodologique | Dashboard | Visible par défaut ; peut être réduit mais jamais supprimé définitivement. Son contenu reste accessible depuis « Méthodologie ». |
| Formulaire rectification | Contact | Demande type d'erreur, commune, élu/société/parcelle concerné, description, source ou justificatif optionnel. Aucune publication automatique. |

## State Patterns

| State | Surface | Treatment |
|---|---|---|
| Chargement commune | Dashboard | Skeleton des indicateurs + tuiles carte progressives ; ne pas bloquer la carte entière si les géométries arrivent avant les tableaux. |
| Commune sans lien identifié | Dashboard | « Aucun lien élu–société–parcelle n'a été identifié dans les sources actuelles. Cela ne signifie pas absence de patrimoine. » Lien méthodologie. |
| Recherche sans résultat | Accueil | « Aucune commune ne correspond. Vérifiez l'orthographe ou le code postal. » Pas de redirection. |
| Homonymes incertains | Méthodologie / fiche | Les liens incertains ne sont pas affichés publiquement ; la méthode l'explique. Ne pas montrer une liste de « presque matches ». |
| Données sources anciennes | Dashboard | Badge texte discret « source datée du … » près des indicateurs ; pas d'alerte rouge. |
| Erreur chargement carte | Dashboard | Zone carte remplacée par message d'erreur + action « Réessayer » ; liste et méthodologie restent disponibles si leurs données chargent. |
| Erreur données tabulaires | Dashboard | Indicateurs et liste affichent état indisponible ; carte reste consultable si ses géométries chargent. |
| Mobile | Dashboard | Carte en premier ; panneau élus via onglet/feuille ; pop-ups adaptées en bas d'écran sans recouvrir totalement la carte. |
| Lien partagé profond | Dashboard/fiche | Restaurer commune, filtres essentiels et sélection si possible ; si un identifiant n'existe plus, afficher la commune avec message de lien obsolète. |

## Interaction Primitives

- Clic/tap pour sélectionner commune, parcelle, élu, filtre.
- `Esc` ferme pop-up, panneau modal ou menu de filtre.
- `Tab` suit l'ordre visuel : en-tête → indicateurs → carte → filtres → liste.
- `/` focusse la recherche commune depuis l'accueil.
- Sur la liste élus, les flèches clavier parcourent les lignes si un pattern grid/listbox est implémenté.
- Les tooltips sont accessibles au focus clavier et au tap, jamais uniquement au survol.
- Les actions de zoom carte sont également disponibles par boutons `+`/`−` pour utilisateurs clavier/tactile.

**Interdits MVP :** scroll infini, classement par « niveau de risque », animation de révélation spectaculaire, heatmap accusatoire, notifications, dark patterns de création de compte, modales empilées.

## Accessibility Floor

Comportemental. Le contraste visuel détaillé vit dans `DESIGN.md`.

- Cible WCAG 2.2 AA sur l'ensemble des surfaces publiques.
- La carte possède un résumé texte accessible : nombre de parcelles liées visibles, filtres actifs, commune et périmètre.
- Chaque parcelle cliquable représentée dans la couche interactive a un équivalent listé ou accessible dans la fiche élu/société.
- Les changements de filtres annoncent le nombre de résultats via `aria-live` discret.
- Les pop-ups ont rôle dialogue, titre, focus initial et retour de focus au déclencheur.
- Toutes les icônes décoratives sont ignorées par les lecteurs d'écran ; les icônes porteuses de sens ont un label texte.
- Cibles tactiles minimales 44×44 px.
- `prefers-reduced-motion` désactive transitions non essentielles et animations de zoom automatique.

## Responsive & Platform

| Breakpoint | Behavior |
|---|---|
| `≥ 1024px` | Carte et panneau latéral simultanés. Synthèse en ligne au-dessus. |
| `768–1023px` | Carte large ; panneau réductible à droite ou en bas selon orientation. |
| `< 768px` | Carte pleine largeur d'abord ; onglets « Carte / Élus / Synthèse » ou feuille inférieure. |

Le produit n'est pas une app native au MVP. Les interactions mobiles privilégient recherche, lecture et partage de lien ; l'exploration dense reste meilleure sur desktop.

## Inspiration & Anti-patterns

- **À retenir des cadastres et outils géodata publics :** priorité à la carte, couches explicites, références visibles, légende stable.
- **À retenir des interfaces d'investigation :** traçabilité systématique, filtres combinables, liens profonds partageables.
- **Rejeté — dashboard de scoring :** transformer les données en note ou risque créerait un verdict non présent dans les sources.
- **Rejeté — esthétique “lanceur d'alerte” spectaculaire :** rouges vifs, animations de révélation, titres accusateurs nuit à la crédibilité et à la neutralité.
- **Rejeté — leaderboard des élus :** le tri est un outil d'exploration, pas un podium de suspicion.

## Key Flows

### Flow 1 — Comprendre avant un conseil municipal (Claire, citoyenne à Auray, veille de vote PLU)

1. Claire ouvre l'accueil depuis un lien partagé.
2. Elle tape « Auray » et sélectionne « Auray — 56400 ».
3. Le tableau de bord communal affiche les indicateurs et le bandeau de périmètre.
4. Elle lit que les biens en nom propre ne sont pas couverts.
5. Elle active le filtre « SCI » puis sélectionne une parcelle colorée.
6. La pop-up affiche référence cadastrale, société, SIREN, élu lié et rôle.
7. Elle ouvre la fiche élu et vérifie la date de mise à jour de la source INPI.
8. **Climax :** Claire peut citer précisément le lien public vérifié — parcelle, société, rôle, source datée — tout en comprenant ce que la donnée ne prouve pas.

Échec : aucune parcelle ne correspond au filtre → message neutre et possibilité de réinitialiser les filtres.

### Flow 2 — Vérifier une piste journalistique (Nadia, journaliste locale, avant publication)

1. Nadia ouvre un lien profond vers une fiche élu.
2. Elle contrôle d'abord les dates RNE, INPI et DGFiP visibles.
3. Elle parcourt les sociétés actives, puis distingue une société radiée grâce à son étiquette texte.
4. Elle clique « Zoomer sur la carte » sur un local commercial.
5. La carte centre la parcelle, ouvre la pop-up et conserve le contexte de l'élu.
6. Elle copie l'URL profonde pour son dossier.
7. **Climax :** Nadia dispose d'une piste vérifiable et contextualisée, sans que l'outil écrive la conclusion à sa place.

Échec : l'identifiant de la parcelle n'existe plus après rafraîchissement → retour à la commune avec message « lien obsolète » et données actuelles.

### Flow 3 — Signaler une erreur (M. Le Gall, élu concerné, après notification d'un proche)

1. M. Le Gall ouvre sa fiche depuis un lien.
2. Il constate une société dont il a cessé d'être associé.
3. Il clique « Signaler une erreur ou une donnée obsolète ».
4. Le formulaire préremplit commune, élu et société si le contexte est disponible.
5. Il décrit la cession et ajoute une référence de publication officielle.
6. **Climax :** l'interface confirme que la demande est enregistrée pour vérification, sans promettre un retrait immédiat ni exposer publiquement la demande.

Échec : pièce ou référence indisponible → le formulaire accepte tout de même la description, mais indique que la vérification peut être plus longue.
