# Copilote administratif — Skills Pack

Prototype contrôlé d'un copilote administratif destiné à réduire les tâches répétitives tout en conservant la validation humaine, la traçabilité et la maîtrise des données.

> **Statut : prototype V1 limité en cours de validation.** Les compétences SK1, SK2, SK5 et SK8 disposent d'une première implémentation et de tests automatisés. Cela ne signifie pas qu'elles sont prêtes à l'usage professionnel.

## Périmètre V1

| Skill | Capacité disponible | Limites actuelles |
|---|---|---|
| SK1 — Lecteur de documents | Extraction de TXT, MD, CSV, JSON, DOCX et PDF | OCR, images et PPTX non pris en charge ; revue humaine des extractions |
| SK2 — Remplisseur de formulaires | Mapping de champs, priorité des sources, détection de conflits | Pas de remplissage graphique de formulaires PDF ou Web |
| SK5 — Générateur Office | Génération DOCX et XLSX | PPTX/PDF et aperçu visuel non disponibles |
| SK8 — Assistant conversationnel | Planification déterministe et orchestration préparatoire | Pas de LLM, pas d'envoi, de signature ni d'action Web |

SK3 (signature), SK4 (actionneur Web), SK6 (planificateur) et SK7 (macros) restent spécifiés uniquement.

## Installation Windows

1. Installer Python 3.10 ou supérieur.
2. Ouvrir PowerShell dans le dossier du dépôt.
3. Exécuter `Set-ExecutionPolicy -Scope Process Bypass` si nécessaire.
4. Lancer `./install.ps1`.
5. Lancer les tests :

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Principes de sécurité

- Aucune donnée manquante n'est inventée.
- Les valeurs historiques ne sont que des suggestions.
- Les champs contradictoires restent en attente.
- Les documents produits sont des brouillons à relire.
- Aucune transmission, signature, publication, suppression ou paiement n'est exécuté par cette V1.
- Ne pas utiliser de données personnelles ou financières réelles dans les tests automatisés.

## Documentation

- `docs/copilote-administratif.md` : spécification fonctionnelle de référence.
- `docs/workflows-copilote.md` : workflows de conception.
- `docs/architecture-technique-v1.md` : architecture et limites de l'implémentation.
- `docs/plan-tests-acceptation-v1.md` : scénarios et critères d'acceptation.

## Maturité

Les tests automatisés constituent une preuve technique limitée. Avant toute utilisation réelle, une installation Windows doit être vérifiée, les fichiers générés doivent être ouverts avec une suite bureautique, des documents représentatifs non sensibles doivent être testés et une revue sécurité/confidentialité doit être menée.

Aucune licence de diffusion n'est définie à ce stade.
