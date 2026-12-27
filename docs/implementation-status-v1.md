# État d'implémentation — V1

Mise à jour proposée dans la branche de prototype. Cette note complète la matrice initiale sans la réécrire : la spécification fonctionnelle reste la source de référence du comportement attendu.

| Skill | État proposé | Périmètre vérifié | À compléter |
|---|---|---|---|
| SK1 | Prototype | TXT/MD/CSV/JSON/DOCX/PDF ; tests d'extraction et refus de prétendre faire l'OCR | OCR, images, PPTX, extraction avancée et localisation précise des champs |
| SK2 | Prototype | Priorité des sources, conflits, champs en attente, historique en suggestion | Modèles réels, formulaires PDF/Web, validation métier des mappings |
| SK5 | Prototype limité | DOCX/XLSX ; contrôles des champs requis ; ouverture d'un DOCX généré | PPTX/PDF, aperçu visuel, contrôle des calculs et mise en page plus poussé |
| SK8 | Prototype limité | Demande ambiguë, données manquantes, arrêt sur échec amont, blocage des actions sensibles | Dialogue LLM, orchestration extensible, journal d'exécution et reprise |

## Résultat de la recette locale

- 14 tests automatisés exécutés dans l'environnement de développement ;
- tests couvrant le contrat commun, la machine à états, les quatre skills, les champs ambigus, l'arrêt sur erreur et l'absence d'action externe ;
- ces résultats ne prouvent pas l'installation sur Windows ni la conformité de sécurité en production.

## Décisions techniques explicites

- Python >= 3.10 ;
- `python-docx`, `openpyxl` et `pypdf` comme dépendances ;
- pas de stockage persistant, de connexion externe ou d'agent autonome ;
- `main` reste inchangée ; la revue s'effectue via une branche et une PR en brouillon.
