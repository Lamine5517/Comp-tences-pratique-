# Workflows du Copilote administratif

> **Statut : modèle de conception.** Les workflows ci-dessous décrivent des séquences attendues. Ils ne prouvent pas que les skills sont implémentés.

## 1. Contrat commun d’exécution

Le diagramme autonome est disponible dans [`workflow-state-machine.mmd`](workflow-state-machine.mmd).

Chaque workflow doit être exécuté comme une machine à états :

```text
DRAFT → READY → RUNNING → REVIEW_REQUIRED → COMPLETED
                           ├→ PAUSED
                           ├→ FAILED
                           └→ CANCELLED
```

### États

- `DRAFT` : définition incomplète ou en cours de configuration ;
- `READY` : entrées et prérequis vérifiés ;
- `RUNNING` : exécution d’une étape non sensible ;
- `REVIEW_REQUIRED` : validation humaine obligatoire avant de continuer ;
- `PAUSED` : attente d’une information, d’un site ou d’une intervention ;
- `COMPLETED` : résultat vérifié et rapport disponible ;
- `FAILED` : échec non récupérable ou nombre de tentatives atteint ;
- `CANCELLED` : arrêt demandé par l’utilisateur.

### Règles communes

1. Prévisualiser le plan avant la première action externe.
2. Demander une confirmation avant l’envoi, la signature, la publication, le paiement, la suppression ou toute modification irréversible.
3. Ne jamais contourner un CAPTCHA, une authentification multifacteur ou un contrôle de sécurité.
4. Ne jamais considérer une simulation comme une action exécutée.
5. Journaliser les étapes, statuts, durées et erreurs sans stocker de secrets.
6. Limiter les nouvelles tentatives : `max_attempts: 3` par défaut, avec temporisation progressive.
7. Reprendre uniquement à partir du dernier point vérifié et idempotent.
8. Produire un rapport indiquant les actions réussies, ignorées, en attente et échouées.

### Format minimal d’un workflow

```yaml
id: workflow.example
version: "1.0.0"
status: draft
owner: "à définir"
inputs: []
steps: []
confirmation_points: []
error_policy:
  max_attempts: 3
  backoff: exponential
outputs: []
```

Les durées et taux de réussite sont des mesures à collecter, jamais des valeurs à déclarer avant un test réel.

---

## 2. Architecture d’orchestration

```mermaid
flowchart TD
    U[Utilisateur] --> A[Assistant conversationnel]
    A --> V{Entrées suffisantes ?}
    V -->|Non| Q[Demander les informations manquantes]
    Q --> A
    V -->|Oui| P[Prévisualiser le plan]
    P --> C{Confirmation requise ?}
    C -->|Oui| H[Validation humaine]
    C -->|Non| O[Orchestrateur]
    H -->|Refus| X[Annuler]
    H -->|Accord| O
    O --> S[Exécuter une étape]
    S --> R{Résultat vérifié ?}
    R -->|Oui| N{Étapes restantes ?}
    R -->|Non récupérable| F[Échec + rapport]
    R -->|Intervention requise| W[Pause + notification]
    W --> H
    N -->|Oui| S
    N -->|Non| D[Rapport final]
```

La base de connaissances peut conserver des modèles, préférences et résultats anonymisés. Elle ne doit pas devenir un stockage implicite de documents sensibles.

---

## 3. Workflow A — Préparer une candidature

### Objectif

Analyser une offre, préparer un dossier et laisser l’utilisateur décider s’il souhaite le transmettre. Le workflow ne soumet jamais une candidature sans confirmation finale.

### Étapes

| Étape | Skill | Action | Validation |
|---:|---|---|---|
| 1 | SK1 | Lire l’offre et extraire critères, contacts et échéances | Contrôler les champs incertains |
| 2 | SK2 | Proposer les données correspondantes du profil | Confirmer les données personnelles |
| 3 | SK5 | Générer CV adapté et lettre à partir d’un modèle | Relire l’aperçu |
| 4 | SK4 | Ouvrir la plateforme et préremplir sans soumettre | Arrêt avant envoi |
| 5 | SK3 | Préparer un éventuel document de consentement | Signature explicite séparée |
| 6 | SK5 | Produire le récapitulatif | Vérifier les pièces jointes |
| 7 | SK4 | Soumettre si l’utilisateur confirme | Confirmation finale obligatoire |
| 8 | SK6 | Créer un rappel de suivi | L’utilisateur choisit la date |

### Limites

Une connexion, un CAPTCHA, une signature ou une question ambiguë entraîne une pause. Le workflow ne doit pas présenter « candidature envoyée » tant qu’une confirmation de la plateforme n’a pas été vérifiée.

### Exemple de configuration

```yaml
id: candidature.prepare
version: "1.0.0"
inputs:
  - offre_emploi.pdf
  - profil_confirme.json
mode: preview
confirmation_points:
  - before_upload
  - before_submit
outputs:
  - analyse_offre.json
  - dossier_candidature/
  - recapitulatif.pdf
```

---

## 4. Workflow B — Produire un rapport Office

### Objectif

Lire des données autorisées, calculer des indicateurs vérifiables et générer un rapport DOCX, XLSX, PPTX ou PDF.

### Étapes

1. SK6 déclenche le workflow selon un calendrier configuré, ou SK8 le lance manuellement.
2. SK1 lit la source et signale les colonnes manquantes.
3. SK5 calcule les indicateurs et conserve les unités et périodes.
4. SK5 génère les fichiers à partir d’un modèle.
5. Une vérification compare les totaux et les valeurs sources.
6. L’utilisateur valide avant diffusion ou signature.
7. SK6 programme éventuellement le prochain rapport ou rappel.

La distribution, l’archivage et la signature sont des étapes distinctes. SK6 ne remplace pas un système d’archivage et SK4 ne doit pas envoyer automatiquement un rapport sans autorisation.

```yaml
id: rapport.mensuel
version: "1.0.0"
schedule:
  frequency: monthly
  day: 1
  time: "09:00"
  timezone: Europe/Paris
inputs:
  - source: ventes.xlsx
    access: read_only
outputs:
  - rapport.xlsx
  - rapport.docx
  - synthese.pptx
confirmation_points:
  - before_distribution
```

---

## 5. Workflow C — Préremplir un formulaire Web

### Objectif

Préremplir un formulaire autorisé sans contourner les protections du site.

### Séquence de contrôle

1. Vérifier que l’URL et l’usage sont autorisés.
2. Observer la page en mode lecture seule.
3. Identifier les champs et leur niveau de confiance.
4. Proposer le mapping à l’utilisateur si un champ est ambigu.
5. Remplir les champs non sensibles ou confirmés.
6. S’arrêter avant la soumission.
7. Demander une confirmation et soumettre une seule fois.
8. Vérifier le message de résultat et produire une preuve non sensible.

CAPTCHA, MFA, changement de domaine, paiement ou consentement juridique déclenchent `PAUSED`. Il n’y a pas de nouvelle tentative automatique sur une soumission déjà acceptée.

---

## 6. Workflow D — Circuit de signature

### Objectif

Préparer et suivre un circuit de signature auprès d’un fournisseur choisi par l’utilisateur.

### Séquence

1. Vérifier l’intégrité et la version du document.
2. Détecter les zones de signature et demander confirmation de leur emplacement.
3. Identifier les signataires et l’ordre.
4. Générer un aperçu.
5. Demander l’autorisation d’envoyer l’enveloppe.
6. Suivre les statuts du fournisseur : `draft`, `sent`, `viewed`, `signed`, `declined`, `expired`, `cancelled`.
7. Archiver la version et le journal conformément à la politique de conservation.

Le workflow ne promet pas une valeur juridique uniforme. Le QR code, l’horodatage et le certificat dépendent du fournisseur et du cadre applicable.

---

## 7. Workflow E — Proposer des automatisations

### Objectif

Détecter des répétitions et proposer une macro ou une tâche planifiée sans enregistrer de secrets ni activer une autonomie implicite.

### Phases

- **Observation** : uniquement après consentement, sur un périmètre défini et pendant une durée limitée ;
- **Suggestion** : présenter le motif détecté, les étapes et les risques ;
- **Simulation** : rejouer sans effet externe ;
- **Activation** : demander l’accord et définir les limites ;
- **Révision** : mesurer les échecs et permettre la désactivation.

Aucune phase ne doit promettre une « autonomie à 95 % ». L’autonomie est une mesure à établir par scénario, avec un taux d’intervention et un taux d’erreur documentés.

---

## 8. Workflow F — Tâche administrative générique

```mermaid
flowchart TD
    A[Demande] --> B[Clarification]
    B --> C[Plan et prérequis]
    C --> D[Préparation]
    D --> E[Contrôle qualité]
    E -->|À corriger| D
    E -->|Valide| F{Action sensible ?}
    F -->|Oui| G[Confirmation]
    F -->|Non| H[Exécution]
    G -->|Accord| H
    G -->|Refus| I[Annulation]
    H --> J[Contrôle du résultat]
    J --> K[Rapport et journal]
```

Le workflow générique ne force pas les étapes « signature », « distribution » ou « archivage ». Elles sont ajoutées seulement si la demande et les autorisations le justifient.

---

## 9. Workflow G — Gestion des erreurs

| Catégorie | Réponse par défaut | Action humaine |
|---|---|---|
| Timeout réseau | Réessais bornés avec temporisation | Intervention après la limite |
| Champ absent ou ambigu | Ne pas inventer ; passer en revue | Fournir ou confirmer la valeur |
| Formulaire modifié | Mettre en pause et recalculer le mapping | Valider le nouveau mapping |
| CAPTCHA ou MFA | Pause immédiate | Intervention manuelle |
| Erreur de signature | Conserver le document original et le diagnostic | Vérifier le fournisseur et le certificat |
| Donnée sensible exposée | Arrêt et masquage du journal | Évaluer l’incident |
| Résultat inconnu après envoi | Ne pas renvoyer automatiquement | Vérifier le statut auprès du service |

Chaque erreur doit recevoir un `error_code`, un message compréhensible, l’étape concernée, la possibilité de reprise et la date du dernier essai.

---

## 10. Workflow H — Amélioration continue

```mermaid
flowchart LR
    A[Exécutions consenties] --> B[Métriques anonymisées]
    B --> C[Analyse des échecs et délais]
    C --> D[Proposition documentée]
    D --> E[Revue humaine]
    E -->|Refus| F[Conserver la version]
    E -->|Accord| G[Test hors production]
    G --> H{Critères atteints ?}
    H -->|Non| F
    H -->|Oui| I[Publier une nouvelle version]
    I --> J[Surveiller et pouvoir revenir en arrière]
```

### Métriques à collecter

- durée par étape et durée totale ;
- nombre d’interventions humaines ;
- taux de réussite vérifiée ;
- taux d’échec par catégorie ;
- nombre de reprises ;
- satisfaction, si mesurée avec une méthode définie ;
- coût ou volume de ressources, si pertinent.

Les valeurs comme « 98,5 % », « 4,8/5 » ou « 3,5x » ne doivent être ajoutées qu’avec une période, un échantillon, une définition et une source. Sinon, elles restent des objectifs ou des valeurs d’exemple explicitement marquées.

---

## 11. Commandes proposées

Ces commandes sont des exemples d’interface, pas des commandes disponibles tant qu’un exécuteur n’est pas implémenté :

```bash
copilot workflow validate candidature.prepare
copilot workflow preview candidature.prepare --input offre_emploi.pdf
copilot workflow run candidature.prepare --confirm-before-submit
copilot workflow status candidature.prepare
copilot workflow report candidature.prepare --output recapitulatif.json
copilot workflow pause candidature.prepare
copilot workflow cancel candidature.prepare
```

Une commande d’exécution doit retourner un identifiant de run et un statut. Elle ne doit pas afficher de secret dans la sortie.

---

## 12. Critères d’acceptation

Un workflow peut passer de **Spécifié** à **Prototype** lorsque :

- ses entrées et sorties sont définies ;
- ses étapes sensibles ont un point de confirmation ;
- ses erreurs principales ont un comportement documenté ;
- un test avec données non sensibles est reproductible ;
- aucun résultat simulé n’est présenté comme réel.

Il peut passer à **Testé** lorsque les scénarios nominaux, les erreurs et l’annulation sont couverts. Le niveau **Prêt à l’usage** exige en plus une revue de sécurité, une politique de conservation des données et une documentation des limites.
