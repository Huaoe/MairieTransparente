Voici le PRD de la Version 2 (V2) de la plateforme. Cette version fait évoluer l'outil d'une simple cartographie du patrimoine des élus vers un système complet de veille éthique, de détection des réseaux indirects (cercle familial/associés) et d'analyse automatisée des actes municipaux.

PRD — Version 2.0 : « Radar Éthique, Réseaux Indirects & Veille des Actes Municipaux »

Version : 2.0 (Évolution post-MVP)
Statut : Prêt pour spécification technique
Prérequis : V1 déployée (Base RNE + INPI niveau 1 + Cadastre MAJIC + MapLibre)

1. Objectifs de la Version 2

La V1 permettait de voir ce que possède un élu via ses propres sociétés. La V2 vise à lever les trois principaux angles morts de la transparence locale :
1. L'opacité des prête-noms et montages familiaux : Identifier les intérêts indirects (conjoints, enfants, co-associés de SCI, holdings).
2. L'attribution de l'argent public : Détecter si les sociétés liées de près ou de loin à un élu remportent des marchés publics ou des subventions.
3. Le contrôle effectif en séance : Vérifier si l'élu respecte ses obligations déontologiques (déport lors des votes sensibles, assiduité) en analysant automatiquement les procès-verbaux des conseils municipaux.

2. Nouvelles Fonctionnalités (Périmètre V2)


Module 1 : Graphe des Intérêts Indirects (Cercle familial & Co-associés)

• Détection des co-associés (Niveau 2 INPI) : Lorsqu'un élu est associé ou gérant d'une société (notamment une SCI familiale), le système extrait tous les autres associés/dirigeants de cette structure, puis liste les autres entreprises dirigées par ces mêmes personnes.
• Détection par adresse commune (SIRENE) : Identification des sociétés actives domiciliées exactement à la même adresse postale que le siège social d'une société de l'élu (permettant de repérer les entreprises du conjoint domiciliées au foyer).
• Remontée des Holdings (Bénéficiaires effectifs - RBE) : Si une société titulaire d'un bien est détenue par une personne morale (SAS/Holding), l'algorithme remonte jusqu'aux personnes physiques bénéficiaires effectives.
• Filtrage RGPD strict (Affichage conditionnel) : Les sociétés des proches (non-élus) ne sont affichées sur la plateforme que si elles présentent un point de contact avéré avec la commune (détention d'une parcelle locale, marché public ou subvention).

Module 2 : Veille de la Commande Publique (Croisement DECP)

• Ingestion quotidienne des DECP : Croisement automatique entre le SIRET de la commune (et de son EPCI/intercommunalité) et les SIREN des sociétés liées aux élus (Niveau 1 et Niveau 2).
• Alerte « Marché Public » : Badge d'alerte sur la fiche de l'élu et de l'entreprise indiquant l'objet du marché, le montant HT, la date de notification et la procédure utilisée (appel d'offres vs procédure adaptée sans publicité).
• Indicateur de transparence DECP : Affichage du volume total de marchés publiés par la commune par rapport à la moyenne des communes de même strate démographique (détection de la sous-déclaration).

Module 3 : Scraping & Analyse IA des Conseils Municipaux

• Crawler de sites municipaux : Robot découvrant et téléchargeant automatiquement les PDF (ordres du jour, délibérations, procès-verbaux) publiés sur le site officiel de la mairie (via l'API Annuaire Service-Public).
• Extraction structurée par LLM : Transformation des PDF (avec passe OCR si document scanné) en données JSON structurées :
	• Liste des présents, absents et procurations (calcul du taux d'assiduité par élu).
	• Extraction des parcelles cadastrales, noms d'entreprises ou d'associations cités dans chaque délibération.
	• Extraction des mentions de déport (« M. X ne prend pas part au vote et quitte la salle »).
• Moteur de croisement « Alerte Conflit d'Intérêts » : Si une délibération concerne une parcelle ou une société liée à un élu (Niveau 1 ou 2) et que le LLM ne détecte pas de mention de déport pour cet élu -> génération d'une Alerte de vigilance (avec lien direct vers la page du PDF source).

Module 4 : Score de Transparence & Référentiel Éthique

• Grille d'évaluation inspirée des standards éthiques (type charte Anticor) : Attribution d'un score factuel à la commune basé uniquement sur des critères vérifiables :
	• Critère 1 : Publication régulière des PV et délibérations en ligne (Oui/Non).
	• Critère 2 : Publication des données DECP de commande publique (Oui/Non).
	• Critère 3 : Taux d'assiduité moyen du conseil municipal (%).
	• Critère 4 : Traçabilité des déports lors des votes impliquant des intérêts détectés (Oui/Non).
	• Critère 5 : Cumul des mandats exécutifs (détecté via RNE).

Module 5 : Crowdsourcing Modéré & Droit de Réponse

• Contribution citoyenne : Formulaire permettant aux utilisateurs de soumettre l'URL de la page des délibérations (si le robot ne l'a pas trouvée) ou de signaler un lien familial/associatif (avec obligation de fournir un lien vers une source publique vérifiable).
• Espace Contradictoire (Droit de réponse) : Bouton « Signaler une erreur / Apporter une précision » sur chaque alerte, permettant à un élu ou à une mairie de publier une réponse officielle (ex : preuve de déport omise dans le PV, cession récente de parts sociales) qui s'affichera directement sous l'alerte.

3. Architecture Technique & Data Pipeline (Évolutions V2)


3.1 Nouvelles tables de base de données (PostgreSQL / PostGIS)

• personnes_liees : id, nom, prenom, mois_annee_naissance, type_lien (co_associe, meme_adresse, beneficiaire_effectif), elu_reference_id.
• marches_publics : id_decp, siret_acheteur, siren_titulaire, montant_ht, objet, date_notification, procedure.
• actes_municipaux : id, code_insee, date_seance, url_source_pdf, hash_md5, statut_ocr, json_extrait.
• alertes_vigilance : id, elu_id, type_alerte (decp_direct, decp_indirect, vote_sans_deport_foncier), niveau_confiance, document_source_id, reponse_officielle_texte.

3.2 Stack Technique Additionnelle

• Crawling & Scraping : Python + Playwright (pour les sites mairies en JavaScript) + Crawl4AI.
• OCR & Parsing : PyMuPDF (extraction native) + PaddleOCR (fallback pour les scans).
• Pipeline LLM : API modèle léger à haut débit (ex: Mistral Small ou Gemini Flash) avec sortie structurée (JSON Schema strict) pour limiter les coûts (< 0,01 € par conseil municipal analysé).

4. Garde-fous Juridiques et Déontologiques (Critique)

1. Neutralité sémantique absolue : Interdiction d'utiliser les termes « corruption », « prise illégale d'intérêts » ou « fraude » dans l'interface. Utiliser exclusivement des formulations factuelles : « Lien d'intérêt détecté », « Absence de mention de déport relevée dans le PV ».
2. Protection de la vie privée des proches (RGPD) : Aucune page profil dédiée n'est créée pour un conjoint ou un associé non-élu. Leurs informations n'apparaissent qu'en sous-niveau d'une fiche élu, uniquement pour justifier le lien avec un bien communal ou un marché public.
3. Indépendance de marque : Mentionner explicitement dans le pied de page que les critères d'évaluation s'inspirent des bonnes pratiques de transparence publique (telles que promues par les associations citoyennes comme Anticor), sans revendiquer d'affiliation officielle ni utiliser leurs logos sans accord écrit.

5. Plan de Déploiement V2 (Phasage)

• Sprint 1 (Semaines 1-2) : Ingestion DECP + Croisement Marchés Publics sur les sociétés de Niveau 1.
• Sprint 2 (Semaines 3-4) : Algorithme de graphe Niveau 2 (co-associés INPI + adresse commune SIRENE) avec filtre RGPD.
• Sprint 3 (Semaines 5-7) : Développement du crawler de sites mairies et du pipeline d'extraction LLM sur 20 communes pilotes.
• Sprint 4 (Semaine 8) : Intégration de l'interface d'alertes, du module de droit de réponse et mise en production.
Souhaitez-vous que nous passions à la pratique sur l'une de ces briques techniques :
Rédiger le prompt système JSON pour l'extraction automatique des présences, délibérations et déports par IA ?Écrire le script Python permettant de croiser les fichiers DECP (Marchés publics) avec une liste de SIREN ?
