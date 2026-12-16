# Évolutions post-MVP — Transparence Locale

Ces évolutions sont explicitement hors MVP mais préservées pour la vision produit.

## Source V2 consignée

Le PRD complet « Radar Éthique, Réseaux Indirects & Veille des Actes Municipaux » est conservé dans [`../../planning-artifacts/prd-v2-radar-ethique.md`](../../planning-artifacts/prd-v2-radar-ethique.md). Il est une entrée de vision post-MVP, pas un engagement d'implémentation dans la V1.

## Modules V2 envisagés

1. **Graphe des intérêts indirects** — co-associés INPI niveau 2, sociétés à adresse commune, holdings et bénéficiaires effectifs, avec affichage conditionnel pour limiter l'exposition des proches non élus.
2. **Veille de la commande publique** — ingestion DECP, croisement acheteur/titulaires, badges factuels sur marchés publics et indicateur de publication communale.
3. **Analyse des actes municipaux** — découverte des PDF de conseils, OCR/extraction LLM structurée, assiduité, délibérations citées et mentions de déport.
4. **Alertes de vigilance vérifiables** — signalement factuel avec lien vers la source PDF ou DECP lorsqu'un vote ou marché touche un intérêt détecté, sans qualification pénale automatisée.
5. **Score de transparence communal** — critères publics vérifiables : publication des actes, publication DECP, assiduité moyenne, traçabilité des déports et cumul exécutif.
6. **Crowdsourcing modéré et droit de réponse** — contribution sourcée et réponse officielle affichée sous une alerte après modération.

## Autres V2+ envisagées

1. **Historique et transactions DVF** — croiser les parcelles avec Demandes de Valeurs Foncières pour afficher prix et date d'achat lorsque disponibles.
2. **Zonage urbanisme GPU** — superposer le Géoportail de l'Urbanisme pour distinguer zones constructibles (U/AU) et zones agricoles/naturelles (A/N).
3. **Export CSV / PDF** — produire un rapport téléchargeable par commune pour journalistes, associations et élus.

## Garde-fous spécifiques à préserver

- Neutralité sémantique absolue : pas de « corruption », « prise illégale d'intérêts » ou « fraude » dans l'interface ; uniquement des constats sourcés.
- Protection renforcée des proches non élus : pas de page profil dédiée ; exposition limitée au strict nécessaire pour justifier un lien communal ou un marché public.
- Toute analyse IA doit garder une provenance documentaire cliquable, un niveau de confiance et une revue humaine avant publication d'une alerte sensible.
- Les références aux bonnes pratiques associatives ne doivent impliquer ni affiliation ni usage de marque sans accord.

## Critères de réactivation

Ces sujets pourront entrer dans un nouveau cycle BMAD lorsque le MVP aura validé :

- la fiabilité du rapprochement élu-dirigeant ;
- la performance cartographique ;
- la conformité RGPD ;
- l'utilité réelle auprès des personas prioritaires.
