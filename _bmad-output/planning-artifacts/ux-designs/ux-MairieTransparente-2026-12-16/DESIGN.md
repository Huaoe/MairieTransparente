---
name: MairieTransparente
description: Interface citoyenne de transparence locale, sobre et data-first, pour explorer des liens publics entre élus, sociétés et parcelles sans produire de verdict.
status: final
updated: 2026-12-16
colors:
  surface-base: '#F7F5EF'
  surface-raised: '#FFFFFF'
  surface-muted: '#EEF2F2'
  ink-primary: '#17252A'
  ink-secondary: '#5C6B70'
  ink-disabled: '#9AA7AA'
  border-hairline: '#D9E0E2'
  primary: '#0B5D66'
  primary-foreground: '#FFFFFF'
  primary-hover: '#084A51'
  accent: '#C77D2A'
  accent-foreground: '#17252A'
  info: '#2C6E9B'
  warning-surface: '#FFF4E5'
  warning-ink: '#7A4B12'
  danger: '#B42318'
  map-parcel-linked: '#D97706'
  map-parcel-selected: '#0B5D66'
  map-parcel-muted: '#A8B8BB'
typography:
  display:
    fontFamily: Public Sans
    fontSize: 32px
    fontWeight: '650'
    lineHeight: '1.2'
    letterSpacing: -0.02em
  title:
    fontFamily: Public Sans
    fontSize: 24px
    fontWeight: '650'
    lineHeight: '1.25'
  section:
    fontFamily: Public Sans
    fontSize: 18px
    fontWeight: '650'
    lineHeight: '1.35'
  body:
    fontFamily: Public Sans
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.55'
  body-strong:
    fontFamily: Public Sans
    fontSize: 16px
    fontWeight: '650'
    lineHeight: '1.45'
  meta:
    fontFamily: Public Sans
    fontSize: 13px
    fontWeight: '500'
    lineHeight: '1.4'
  data:
    fontFamily: Public Sans
    fontSize: 15px
    fontWeight: '600'
    lineHeight: '1.35'
rounded:
  sm: 6px
  md: 10px
  lg: 16px
  full: 9999px
spacing:
  '1': 4px
  '2': 8px
  '3': 12px
  '4': 16px
  '5': 24px
  '6': 32px
  '7': 48px
  gutter: 24px
  margin-mobile: 16px
  margin-desktop: 32px
components:
  button-primary:
    background: '{colors.primary}'
    foreground: '{colors.primary-foreground}'
    radius: '{rounded.md}'
  button-secondary:
    background: '{colors.surface-raised}'
    foreground: '{colors.primary}'
    border: '{colors.primary}'
    radius: '{rounded.md}'
  card-synthesis:
    background: '{colors.surface-raised}'
    border: '{colors.border-hairline}'
    radius: '{rounded.lg}'
  warning-banner:
    background: '{colors.warning-surface}'
    foreground: '{colors.warning-ink}'
    border: '{colors.accent}'
    radius: '{rounded.md}'
  map-linked-parcel:
    fill: '{colors.map-parcel-linked}'
    outline: '{colors.map-parcel-selected}'
  filter-chip-active:
    background: '{colors.primary}'
    foreground: '{colors.primary-foreground}'
    radius: '{rounded.full}'
---

## Brand & Style

MairieTransparente doit inspirer confiance sans imiter une administration officielle. La marque est celle d'un outil civique indépendant : factuel, vérifiable, lisible, et volontairement peu spectaculaire. La carte et les données sont le centre de l'expérience ; l'identité visuelle s'efface pour laisser la preuve et la méthode occuper l'espace.

Le ton visuel est **sobre institutionnel indépendant**. Il emprunte la rigueur des interfaces publiques — hiérarchie claire, textes précis, contrastes forts — sans reprendre les codes de l'État français ni suggérer une affiliation officielle. Pas de bleu Marianne dominant, pas de république-logo, pas de langage de communication publique.

L'interface privilégie la densité utile : indicateurs visibles, filtres accessibles, sources datées, limites explicites. Elle évite la gamification, les scores de suspicion, les couleurs accusatrices et les visualisations qui transformeraient un lien public en présomption de faute.

## Colors

La palette est réduite et fonctionnelle.

- **Paper (`{colors.surface-base}`)** est le fond principal. La teinte légèrement chaude évite l'effet tableau d'administration clinique tout en restant neutre.
- **Ink (`{colors.ink-primary}`)** porte le texte principal. Il doit rester proche du noir sans devenir agressif sur de longues listes de données.
- **Teal civique (`{colors.primary}`)** est la couleur d'action principale : recherche, sélection active, zoom, filtres activés. Il signale « agir / vérifier », jamais « accuser ».
- **Amber (`{colors.accent}`)** est réservé aux avertissements méthodologiques et aux éléments demandant attention sans erreur. Sur la carte, `{colors.map-parcel-linked}` matérialise les parcelles liées ; il ne doit jamais être remplacé par du rouge.
- **Info (`{colors.info}`)** sert aux métadonnées de source et aux liens méthodologiques secondaires.
- **Danger (`{colors.danger}`)** est réservé aux erreurs, échecs de chargement et actions destructrices. Il ne colore jamais une relation élu-société.

Toute couleur utilisée pour distinguer des formes juridiques ou des rôles doit avoir un libellé texte associé. La couleur seule ne porte jamais le sens.

## Typography

Une seule famille : **Public Sans**. Elle donne une voix fonctionnelle, très lisible, adaptée aux données publiques et aux longues listes. Les chiffres doivent utiliser des variantes tabulaires lorsque le moteur de rendu le permet, particulièrement dans les indicateurs, SIREN, références cadastrales et surfaces.

- `display` est réservé à la page d'accueil et aux grands états vides.
- `title` ouvre une fiche commune ou une page méthodologique.
- `section` structure les blocs : synthèse, carte, liste des élus, sources.
- `body` porte les explications et la méthodologie.
- `data` porte les valeurs chiffrées, identifiants et références cadastrales.
- `meta` porte les dates de source, étiquettes, filtres et mentions courtes.

Aucune majuscule en corps large n'est utilisée pour les rôles ou catégories. Les libellés restent en casse naturelle afin de ne pas produire d'effet d'accusation ou d'alerte permanente.

## Layout & Spacing

Le rythme suit une échelle 4 / 8 / 12 / 16 / 24 / 32 / 48 px. Les marges sont `{spacing.margin-mobile}` sous 768 px et `{spacing.margin-desktop}` au-delà.

La page communale est une composition en trois zones :

1. en-tête synthétique avec commune, dates de sources et indicateurs ;
2. carte principale, prioritaire en largeur ;
3. panneau latéral d'élus et filtres.

Sur desktop (`≥ 1024px`), carte et panneau cohabitent. Sur tablette et mobile, la carte passe en premier et le panneau devient onglet ou feuille repliable. Les pop-ups parcelles ne doivent jamais masquer simultanément la liste et la carte entière.

Les surfaces importantes respirent : `{spacing.5}` entre sections majeures, `{spacing.3}` ou `{spacing.4}` à l'intérieur des cartes. Les lignes de données restent compactes, mais pas au prix de cibles tactiles trop petites.

## Elevation & Depth

L'élévation est minimale. La hiérarchie vient de la composition, de la couleur de surface et des bordures, non de grandes ombres.

- Les cartes de synthèse utilisent `surface-raised` et une bordure `{colors.border-hairline}`.
- Les panneaux flottants de carte peuvent avoir une ombre légère et diffuse uniquement parce qu'ils recouvrent un fond cartographique complexe.
- Les modales utilisent l'élévation standard du système de composants, sans effet dramatique.

## Shapes

Les formes sont calmes et utilitaires.

- `{rounded.sm}` pour champs, petites cellules et tags de données.
- `{rounded.md}` pour boutons, filtres, pop-ups et bannières.
- `{rounded.lg}` pour cartes de synthèse et grands panneaux.
- `{rounded.full}` uniquement pour chips de filtres et compteurs discrets.

Pas de cartes très arrondies ni de formes playful : l'objet est un instrument d'analyse publique, pas une application de consommation ludique.

## Components

- **Recherche commune** — grand champ sur accueil, coin `{rounded.md}`, bordure `{colors.border-hairline}`, focus `{colors.primary}`. Les suggestions affichent nom, code postal et département.
- **Indicateur communal** — carte `card-synthesis` ; valeur en `data`, libellé en `meta`. Les indicateurs ne doivent pas ressembler à des scores de risque.
- **Carte interactive** — parcelles liées en `map-linked-parcel`; parcelle sélectionnée avec contour `{colors.map-parcel-selected}`; autres parcelles atténuées en `{colors.map-parcel-muted}`.
- **Pop-up parcelle** — surface blanche `{colors.surface-raised}`, `{rounded.md}`, contenu dense mais hiérarchisé. Le SIREN et la référence cadastrale utilisent `data`.
- **Panneau élu** — liste compacte avec tri visible. Chaque ligne expose nom, fonction, nombre de sociétés et nombre de biens, sans badge rouge ni formulation de suspicion.
- **Chip de filtre** — inactif : fond `{colors.surface-raised}`, bordure `{colors.border-hairline}`; actif : `filter-chip-active`.
- **Bandeau méthodologique** — `warning-banner`, visible en haut ou bas de page communale. Il doit être lisible sans occuper l'écran.
- **Lien source** — texte `{colors.info}`, souligné au survol/focus, toujours accompagné d'une date de mise à jour.

## Do's and Don'ts

| Do | Don't |
|---|---|
| Utiliser `{colors.primary}` pour les actions et la sélection | Utiliser rouge/orange pour suggérer un délit ou une alerte |
| Accompagner toute couleur de carte d'un libellé ou d'une légende | Reposer sur la couleur seule pour distinguer SCI, SARL ou SAS |
| Garder les sources et dates visibles près des données | Cacher la méthodologie dans un footer lointain |
| Employer des formulations factuelles : « lié à », « détenu par » | Employer « suspect », « exposé », « révélé », « système » ou verdict implicite |
| Préserver la lisibilité de la carte avant la densité du panneau | Multiplier badges, icônes décoratives et scores |
| Respecter les contrastes WCAG AA sur texte, filtres et focus | Poser du texte directement sur des zones cartographiques sans fond |
