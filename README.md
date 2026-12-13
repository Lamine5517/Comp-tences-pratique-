# Copilote administratif — Skills Pack

Collection de spécifications fonctionnelles pour concevoir un copilote administratif capable d’analyser des documents, préparer des formulaires, orchestrer des tâches et assister l’utilisateur dans ses activités bureautiques.

> **Statut du projet : spécification fonctionnelle.**
> Les skills décrits dans ce dépôt constituent un cadre de conception. Ils ne sont pas encore présentés comme des fonctionnalités implémentées ou garanties.

## Objectifs

Le projet vise à :

- réduire les tâches administratives répétitives ;
- extraire et structurer l’information contenue dans des documents ;
- préparer des formulaires et documents à partir de données validées ;
- automatiser des séquences d’actions avec contrôle humain ;
- conserver une traçabilité des opérations et des validations.

## Principes de conception

1. **Validation humaine** : toute action engageante — envoi, signature, suppression, paiement ou modification irréversible — doit être confirmée par l’utilisateur.
2. **Protection des données** : les documents, identifiants et informations personnelles doivent être traités selon les règles de confidentialité applicables.
3. **Transparence** : chaque résultat doit indiquer les données utilisées, les champs incertains et les actions restant à effectuer.
4. **Réversibilité** : les automatisations doivent privilégier la prévisualisation, l’annulation et la reprise sur erreur.
5. **Traçabilité** : les actions importantes doivent produire un journal horodaté, sans exposer inutilement de données sensibles.
6. **Périmètre explicite** : une capacité décrite dans une fiche n’est pas considérée comme disponible tant qu’elle n’est pas implémentée et testée.

## Skills prévues

| # | Skill | Finalité |
|---:|---|---|
| 1 | Lecteur intelligent de documents | Extraire, classifier et résumer des documents. |
| 2 | Remplisseur de formulaires | Préparer des formulaires à partir de données validées. |
| 3 | Signature électronique | Préparer et suivre un circuit de signature. |
| 4 | Actionneur Web | Exécuter des actions dans une interface avec confirmation. |
| 5 | Générateur de documents Office | Produire des documents structurés à partir de modèles. |
| 6 | Planificateur de tâches répétitives | Définir et suivre des tâches récurrentes. |
| 7 | Enregistreur de macros | Capturer des séquences reproductibles et contrôlées. |
| 8 | Assistant conversationnel | Comprendre les demandes et coordonner les autres skills. |

## Documentation

- La spécification détaillée des skills se trouve dans [`docs/copilote-administratif.md`](docs/copilote-administratif.md).
- La spécification des workflows et de leur orchestration se trouve dans [`docs/workflows-copilote.md`](docs/workflows-copilote.md).

## Convention de maturité

Chaque skill doit être classé selon l’un des niveaux suivants :

- **Spécifié** : le comportement attendu est documenté ;
- **Prototype** : une première version fonctionne sur un périmètre limité ;
- **Testé** : le comportement est couvert par des tests reproductibles ;
- **Prêt à l’usage** : la sécurité, les erreurs, la confidentialité et la documentation ont été vérifiées.

## Prochaines étapes recommandées

1. choisir un premier skill prioritaire ;
2. définir ses entrées, sorties, erreurs et règles de validation ;
3. créer un prototype limité et testable ;
4. ajouter des tests avec des données non sensibles ;
5. documenter les limites avant toute utilisation réelle.

## Licence

Aucune licence n’est encore définie. Ajouter un fichier `LICENSE` avant toute diffusion ou réutilisation publique du code.
