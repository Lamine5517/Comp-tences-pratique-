# Plan de tests et critères d'acceptation — V1

## Scénarios automatisés

| ID | Skill | Scénario | Résultat attendu |
|---|---|---|---|
| SK1-01 | SK1 | Lecture d'un TXT UTF-8 | Texte restitué et champ demandé repéré littéralement |
| SK1-02 | SK1 | OCR demandé | `partial`, OCR déclaré indisponible, aucune donnée inventée |
| SK2-01 | SK2 | Valeur session et valeur document différentes | Priorité à la valeur de session |
| SK2-02 | SK2 | Deux valeurs contradictoires dans une source | Champ en attente et confirmation requise |
| SK2-03 | SK2 | Valeur uniquement dans l'historique | Suggestion non validée, champ non rempli |
| SK5-01 | SK5 | Génération DOCX | Fichier créé puis rouvert avec succès |
| SK5-02 | SK5 | Champ obligatoire absent | Aucune génération, statut `needs_confirmation` |
| SK8-01 | SK8 | Demande de dossier sans pièces | Statut `partial`, informations manquantes listées |
| SK8-02 | SK8 | Demande non déterminée | Clarification demandée |
| SK8-03 | SK8 | Demande incluant un envoi | `needs_confirmation`, aucune action externe |

## Critères de sortie de la branche

- tests automatisés reproductibles ;
- aucune écriture sur `main` ;
- branche isolée et demande de fusion en brouillon ;
- limites de formats et fonctions absentes documentées ;
- CI configurée pour Python 3.10, 3.11 et 3.12.

## Contrôles manuels restant à effectuer

- installation sur un poste Windows réel ;
- ouverture des DOCX/XLSX avec Microsoft Office ou LibreOffice ;
- essais sur des documents administratifs non sensibles représentatifs ;
- revue sécurité, confidentialité, conservation et gestion des erreurs ;
- validation métier des modèles avant usage réel.
