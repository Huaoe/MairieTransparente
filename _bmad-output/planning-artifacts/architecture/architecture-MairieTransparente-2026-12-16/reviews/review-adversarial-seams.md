# Review — adversarial seams

**Verdict:** pass avec risques résiduels explicitement différés.

## Attaques simulées

### Deux builders implementent l'accès DB différemment

- Attaque: un builder utilise un ORM TypeScript, l'autre SQL brut, avec des formes de réponse divergentes.
- Couverture: AD-10 impose postgres.js, SQL paramétré, vues `public.*`, pas d'ORM web.

### Deux builders corrigent les données différemment

- Attaque: un builder modifie directement `public`, l'autre rejoue le pipeline; les lignées divergent.
- Couverture: AD-1, AD-4, AD-8 et AD-9 imposent publication versionnée et rectification isolée.

### Deux builders gèrent la carte différemment

- Attaque: un builder tente un miroir cadastre France entier, l'autre interroge PostGIS à la volée; coût et performance divergent.
- Couverture: AD-6 impose fond DINUM + overlay des seules parcelles liées; miroir PMTiles explicitement différé.

### Deux builders traitent les homonymes différemment

- Attaque: matching fuzzy côté API ou affichage de candidats incertains.
- Couverture: AD-3 centralise le match strict dans le pipeline et interdit la publication des incertains.

### Le formulaire devient un vecteur d'abus

- Attaque: spam massif ou injection de faux signalements sans compte utilisateur.
- Couverture partielle: AD-8 impose honeypot + rate limit; un back-office et une politique de conservation restent à décider avant production.

## Risques résiduels acceptés/différés

- Dépendance runtime au service de tuiles DINUM; fallback/miroir différé.
- Choix exact VPS/Supabase/managed PostgreSQL et budget mensuel.
- Champs INPI réellement accessibles pour matcher nom/prénom/mois/année à l'échelle nationale.
- Propriétaire humain et durée de conservation des rectifications.
