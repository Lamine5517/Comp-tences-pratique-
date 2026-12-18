# Tests

Les tests utilisent uniquement la bibliothèque standard Python et des données non sensibles.

Depuis PowerShell à la racine du projet :

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Le script d’installation ne contient aucune donnée personnelle ni aucun secret.
