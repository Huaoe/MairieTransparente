# Reconcile inputs — SPEC + UX

**Verdict:** les claims porteurs sont couverts ou explicitement différés.

## SPEC

- CAP-1 à CAP-7: couverts dans Capability → Architecture Map.
- Strict matching homonymes: AD-3.
- Open Data uniquement et batch: AD-1, AD-4, AD-9.
- MAJIC jointure SIREN: confirmée par documentation DGFiP 2024; pipeline `enrich`/modèle `PROPERTY_RIGHT` couvre.
- Cadastre Etalab/géométries: AD-6.
- RGPD, masquage naissance, rectification: AD-3, AD-8, conventions privacy.
- Performance carte < 2s: AD-6 + cache convention; à valider par tests de charge pendant l'implémentation.
- Couverture France entière: pipeline national + traitement par lots départements/communes; première passe à mesurer.
- Post-MVP DVF/GPU/holdings/export: correctement hors scope et Deferred.

## UX

- Desktop-first responsive: compatible avec Next.js web et IA.
- Carte cœur de produit: AD-6.
- États d'erreur carte/données: possible car endpoints séparés et healthcheck; pas de contradiction.
- Formulaire rectification: AD-8.
- Neutralité/non-accusation: pas une décision d'infrastructure; reste gouverné par DESIGN/EXPERIENCE.

## Gaps conservés comme questions

- Accès INPI/SFTP et champs exacts de naissance dirigeants.
- Choix provider/budget.
- Dépendance DINUM vs miroir.
- Cadence batch.
- Conservation/revue des rectifications.
