# Copilote administratif — spécification fonctionnelle

## 1. Périmètre et conventions communes

Ce document décrit le comportement attendu des skills. Il s’agit d’une spécification, pas d’une preuve d’implémentation.

### Entrées communes

- `request_id` : identifiant unique de la demande ;
- `user_confirmation` : confirmation explicite lorsqu’une action est sensible ;
- `locale` : langue et conventions régionales, par défaut `fr-FR` ;
- `dry_run` : prévisualisation sans effet externe, par défaut `true` pour les actions sensibles.

### Sorties communes

Chaque skill doit retourner un résultat structuré comprenant au minimum :

```json
{
  "status": "success",
  "request_id": "req_123",
  "warnings": [],
  "requires_confirmation": false,
  "next_actions": []
}
```

Valeurs possibles pour `status` : `success`, `partial`, `needs_confirmation`, `failed` ou `cancelled`.

### Règles de sécurité

- Ne jamais déduire silencieusement une information personnelle incertaine.
- Ne jamais envoyer, signer, supprimer, payer ou publier sans confirmation explicite.
- Masquer les secrets dans les journaux et limiter la conservation des documents.
- Signaler les champs manquants, ambigus ou contradictoires.
- Prévoir un mécanisme d’annulation ou de reprise lorsque l’action est réversible.

---

## 2. Skill 1 — Lecteur intelligent de documents

### Finalité

Analyser un document fourni par l’utilisateur, en extraire les informations utiles et repérer les actions, échéances et zones nécessitant une vérification humaine.

### Entrées

- `source` : fichier local, URL autorisée ou document fourni dans la session ;
- `mode` : `summary`, `extract`, `classify` ou `instructions` ;
- `fields` : liste facultative des champs à rechercher ;
- `language` : `auto` ou code de langue ;
- `ocr` : activation de l’OCR pour les documents scannés.

### Formats ciblés

PDF, DOCX, XLSX, PPTX, TXT, CSV, JSON, JPG, PNG et TIFF, sous réserve des bibliothèques effectivement installées et des limites de taille définies par l’implémentation.

### Sortie indicative

```json
{
  "status": "success",
  "document": {
    "type": "application/pdf",
    "page_count": 3,
    "language": "fr",
    "created_at": null
  },
  "extracted_fields": [
    {"name": "email", "value": "exemple@domaine.test", "confidence": 0.98, "location": "page 1"}
  ],
  "actions_required": [
    {"label": "Signer le document", "location": "page 3", "due_date": null}
  ],
  "summary": "Résumé à générer à partir du document.",
  "warnings": []
}
```

Les valeurs d’exemple ne doivent pas être présentées comme des données réelles. Les dates doivent utiliser un format non ambigu, de préférence ISO 8601 (`YYYY-MM-DD`).

### Limites et contrôles

L’OCR peut produire des erreurs. Toute extraction destinée à un engagement juridique, financier ou administratif doit être relue avant réutilisation.

---

## 3. Skill 2 — Remplisseur de formulaires

### Finalité

Préparer un formulaire à partir d’un modèle et de données explicitement autorisées par l’utilisateur.

### Entrées

- `template` : formulaire ou modèle cible ;
- `data_sources` : profil, documents associés ou valeurs saisies manuellement ;
- `fields` : champs à remplir ou à laisser vides ;
- `interactive` : demande de confirmation pour les champs sensibles.

### Ordre de priorité des sources

1. valeur saisie ou confirmée pendant la session ;
2. donnée du profil explicitement validée ;
3. document associé fiable ;
4. historique, uniquement comme suggestion ;
5. inférence, jamais comme valeur finale automatique.

### Sortie indicative

```json
{
  "status": "needs_confirmation",
  "form_completed": false,
  "fields_filled": 24,
  "fields_pending": 3,
  "fields_ambiguous": 1,
  "confidence_score": 0.95,
  "preview_path": "/documents/preview.pdf",
  "requires_confirmation": true,
  "warnings": ["La date de naissance provient d’une source non confirmée."]
}
```

`confidence_score` est un indicateur d’aide à la revue, pas une garantie de justesse.

### Mapping de champs

```yaml
mapping:
  nom: [nom_famille, last_name, surname]
  prenom: [prénom, first_name, given_name]
  date_naissance: [birth_date, date_of_birth, dob]
  email: [courriel, email_address]
```

Le mapping doit respecter la langue, le contexte du formulaire et le format attendu. Un champ ambigu doit rester en attente plutôt que d’être rempli arbitrairement.

---

## 4. Skill 3 — Signature électronique

### Finalité

Préparer un document pour signature, identifier les signataires et suivre l’état d’un circuit de signature compatible avec le service utilisé.

### Fonctions prévues

- repérer les zones de signature ;
- proposer les signataires et leur ordre ;
- préparer une enveloppe de signature ;
- afficher un aperçu avant envoi ;
- suivre les statuts `draft`, `sent`, `viewed`, `signed`, `declined`, `expired` et `cancelled`.

### Règles impératives

La préparation ne vaut pas signature. L’envoi et toute signature exigent une confirmation explicite, ainsi que le respect du cadre légal et du fournisseur utilisé. Le skill ne doit pas prétendre fournir une valeur juridique uniforme dans tous les pays.

### Sortie indicative

```json
{
  "status": "needs_confirmation",
  "document_id": "doc_123",
  "signers": [
    {"name": "À confirmer", "role": "signataire", "status": "pending"}
  ],
  "preview_path": "/documents/signature-preview.pdf",
  "requires_confirmation": true
}
```

---

## 5. Skill 4 — Actionneur Web (UI automation)

### Finalité

Exécuter une séquence d’actions dans une interface Web autorisée, en affichant les étapes et en s’arrêtant avant toute action sensible.

### Entrées

- URL ou application autorisée ;
- objectif en langage naturel ;
- étapes ou contraintes connues ;
- mode `preview` ou `execute`.

### Cycle d’exécution

1. observer la page sans modifier l’état ;
2. proposer le plan d’actions ;
3. demander confirmation si nécessaire ;
4. exécuter une étape ;
5. vérifier le résultat ;
6. journaliser l’étape ou s’arrêter en cas d’écart.

Le skill ne doit pas contourner un CAPTCHA, une authentification à deux facteurs ou un mécanisme de sécurité. Les identifiants ne doivent pas être écrits dans le dépôt ni dans les logs.

---

## 6. Skill 5 — Générateur de documents Office

### Finalité

Créer un document DOCX, XLSX, PPTX ou PDF à partir de données et d’un modèle validé.

### Entrées

- type de document ;
- modèle ;
- données structurées ;
- règles de mise en page ;
- format de sortie.

### Contrôles de qualité

- vérifier les champs obligatoires ;
- conserver les unités et formats de date ;
- contrôler les calculs et totaux ;
- signaler les débordements de texte ;
- produire un aperçu avant diffusion ;
- ne jamais inventer une donnée absente.

### Sortie indicative

```json
{
  "status": "success",
  "output_path": "/documents/rapport.docx",
  "preview_path": "/documents/rapport-preview.pdf",
  "validation": {
    "required_fields_missing": [],
    "warnings": [],
    "calculations_checked": true
  }
}
```

---

## 7. Skill 6 — Planificateur de tâches répétitives

### Finalité

Définir, planifier et suivre des tâches récurrentes sans exécuter une action externe non confirmée.

### Paramètres

- `task_name` ;
- `schedule` : expression compréhensible ou calendrier explicite ;
- fuseau horaire ;
- date de début et date de fin facultative ;
- politique d’échec et de notification ;
- action à exécuter ou rappel à produire.

### Exemple

```yaml
task_name: Vérifier les factures reçues
schedule:
  frequency: weekly
  day: monday
  time: "09:00"
  timezone: Europe/Paris
action: notify_only
end_date: null
```

Une tâche récurrente doit être désactivable. Le système doit distinguer un simple rappel d’une action automatique pouvant modifier ou transmettre des données.

---

## 8. Skill 7 — Enregistreur de macros

### Finalité

Enregistrer une séquence d’actions reproductible, la transformer en étapes lisibles et permettre sa relecture contrôlée.

### Données enregistrées

Uniquement les éléments nécessaires à la reproduction : application, cible, action, paramètres non sensibles et résultat observé. Les mots de passe, jetons, données bancaires et contenus sensibles doivent être exclus ou masqués.

### Cycle

1. démarrer l’enregistrement ;
2. capturer une étape ;
3. masquer ou exclure les données sensibles ;
4. nommer et documenter la macro ;
5. tester en mode simulation ;
6. exécuter avec arrêt sur divergence.

Les macros ne doivent pas être considérées comme stables si l’interface cible change. Chaque macro doit mentionner ses prérequis et son périmètre.

---

## 9. Skill 8 — Assistant conversationnel

### Finalité

Comprendre une demande administrative, la décomposer en étapes et coordonner les skills appropriées.

### Comportement attendu

- reformuler l’objectif lorsque la demande est ambiguë ;
- distinguer information, préparation et action ;
- annoncer les données nécessaires ;
- proposer un plan avant une action sensible ;
- transmettre le contexte minimal à chaque skill ;
- restituer un résultat synthétique, les avertissements et les prochaines étapes.

L’assistant ne doit pas présenter une action simulée comme accomplie. Il doit dire clairement lorsqu’une demande est hors périmètre ou nécessite une validation humaine.

### Exemple de réponse structurée

```json
{
  "intent": "préparer un dossier de candidature",
  "plan": [
    "analyser le formulaire",
    "extraire les champs requis",
    "proposer les valeurs disponibles",
    "générer un aperçu"
  ],
  "missing_information": [],
  "requires_confirmation": true,
  "status": "needs_confirmation"
}
```

---

## 10. Matrice de maturité initiale

| Skill | Niveau actuel dans ce dépôt | Prochaine preuve attendue |
|---|---|---|
| Lecteur de documents | Spécifié | Test d’extraction sur documents non sensibles. |
| Remplisseur de formulaires | Spécifié | Test de mapping et de champs ambigus. |
| Signature électronique | Spécifié | Prototype avec fournisseur choisi et validation juridique. |
| Actionneur Web | Spécifié | Scénario en mode simulation avec arrêt avant envoi. |
| Générateur Office | Spécifié | Modèle avec contrôle de mise en page et calculs. |
| Planificateur | Spécifié | Test de fuseau horaire, désactivation et reprise. |
| Enregistreur de macros | Spécifié | Test de masquage des secrets et divergence d’interface. |
| Assistant conversationnel | Spécifié | Tests d’ambiguïté, confirmation et erreurs. |

Cette matrice devra être mise à jour au fur et à mesure des implémentations. Elle évite de confondre une idée documentée avec une capacité disponible.
