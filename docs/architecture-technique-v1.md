# Architecture technique — Copilote administratif V1

## Périmètre

Cette première implémentation expérimentale couvre uniquement SK1 (lecture de documents), SK2 (préparation de formulaires), SK5 (génération Office) et SK8 (orchestration conversationnelle). Elle ne met pas en œuvre la signature électronique, l'automatisation Web, les tâches planifiées ou les macros.

## Environnement

- Python 3.10 ou supérieur ;
- dépendances : `python-docx`, `openpyxl`, `pypdf` ;
- installation Windows : `./install.ps1` depuis le dossier du dépôt ;
- tests : `python -m unittest discover -s tests -v`.

## Modules et responsabilités

| Module | Responsabilité | Limite V1 |
|---|---|---|
| `contracts.py` | Contrat commun `SkillResult` et statuts | Pas de stockage persistant des runs |
| `skills/document_reader.py` | Extraction texte TXT, MD, CSV, JSON, DOCX et PDF | OCR, images et PPTX non pris en charge ; extraction PDF à relire |
| `skills/form_filler.py` | Mapping d'alias, priorité des sources, champs ambigus | Pas d'interface graphique ni de remplissage de formulaires PDF/Web |
| `skills/office_generator.py` | Génération DOCX et XLSX | PPTX/PDF et rendu d'aperçu non pris en charge |
| `assistant.py` | Planification déterministe du dossier de mission et orchestration SK1/SK2/SK5 | Pas de LLM, pas d'exécution Web, aucune transmission/signature |
| `workflow.py` | Machine à états des workflows | Pas de persistance ni reprise automatique |

## Contrat commun

Chaque résultat expose `status`, `request_id`, `warnings`, `requires_confirmation`, `next_actions` et `data`. Les statuts sont `success`, `partial`, `needs_confirmation`, `failed` et `cancelled`.

## Règles de sécurité

1. Les données manquantes ne sont jamais inventées.
2. Les conflits au sein d'une même source restent en attente.
3. L'historique ne fournit que des suggestions, jamais une valeur finale.
4. Les actions d'envoi, de signature, de paiement, de publication et de suppression ne sont pas exécutées par la V1.
5. Les documents générés sont des brouillons ; leur revue humaine est obligatoire avant utilisation.
6. Les fichiers sources doivent être traités dans un espace de travail maîtrisé ; cette version ne chiffre pas les fichiers temporaires et ne fournit pas de politique d'archivage.

## Matrice de maturité après prototype

| Skill | Niveau visé après cette branche | Preuve attendue |
|---|---|---|
| SK1 | Prototype | Tests TXT et extraction des formats documentés ; OCR explicitement indisponible |
| SK2 | Prototype | Tests priorité, conflit, champ manquant et historique suggestion |
| SK5 | Prototype limité | Tests de génération DOCX ; XLSX pris en charge mais à compléter par tests dédiés |
| SK8 | Prototype limité | Tests ambiguïté, données manquantes et arrêt avant action sensible |

Un test unitaire réussi ne constitue pas une validation métier complète ni une homologation de sécurité.
