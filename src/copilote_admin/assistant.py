"""SK8 — orchestration conversationnelle déterministe (prototype V1)."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from copilote_admin.contracts import SkillResult, Status
from copilote_admin.skills.document_reader import read_document
from copilote_admin.skills.form_filler import fill_form
from copilote_admin.skills.office_generator import generate_document

SENSITIVE_TERMS = ("envoyer", "envoie", "envoyez", "soumettre", "soumet", "signer", "signe", "payer", "paie", "publier", "publie", "supprimer", "supprime", "transmettre", "transmets")


def prepare_mission_dossier(*, request_id: str, request_text: str, documents: list[str] | None = None,
                            mission_fields: dict[str, Any] | None = None,
                            output_path: str | Path | None = None,
                            user_confirmation: bool = False) -> SkillResult:
    """Prépare le plan de dossier de mission ; aucune transmission/signature n'est exécutée."""
    text = request_text.casefold()
    sensitive = any(term in text for term in SENSITIVE_TERMS)
    if not any(term in text for term in ("mission", "ordre de mission", "dossier")):
        return SkillResult(Status.NEEDS_CONFIRMATION, request_id,
                           ["L'objectif administratif n'est pas suffisamment déterminé."],
                           requires_confirmation=True,
                           data={"intent": "ambiguous", "clarification": "Quel document ou dossier souhaitez-vous préparer ?", "plan": []})
    plan = ["Analyser les pièces disponibles avec SK1.",
            "Extraire les données utiles et signaler les incohérences.",
            "Mapper les champs du dossier avec SK2 ; laisser les champs incertains en attente.",
            "Générer un brouillon DOCX avec SK5 uniquement à partir des données confirmées.",
            "Présenter le résultat et les validations restantes avec SK8."]
    results = []
    for index, source in enumerate(documents or []):
        results.append(read_document(source, request_id=f"{request_id}-sk1-{index+1}", mode="extract"))
    failed_sources = [r for r in results if r.status == Status.FAILED]
    if failed_sources:
        return SkillResult(Status.FAILED, request_id,
                           ["Une étape SK1 a échoué ; l'orchestration est arrêtée et aucun document n'a été généré."],
                           next_actions=["Vérifier l'accès, le format et l'intégrité de la pièce source."],
                           data={"intent": "prepare_mission_dossier", "plan": plan,
                                 "source_results": [r.to_dict() for r in results], "external_action_executed": False})
    missing_inputs = []
    if not documents:
        missing_inputs.extend(["ordre de mission ou pièce source", "modèle ou liste des champs attendus"])
    fields = mission_fields or {}
    if not fields:
        missing_inputs.extend(["identité du missionnaire", "objet et destination de la mission", "dates et durée", "moyen de transport et prise en charge"])
    if sensitive:
        return SkillResult(Status.NEEDS_CONFIRMATION, request_id,
                           ["La transmission ou la signature n'est pas implémentée dans cette V1 ; aucune action externe n'a été exécutée."],
                           requires_confirmation=True, next_actions=["Finaliser et relire le brouillon, puis utiliser un canal autorisé avec validation explicite."],
                           data={"intent": "prepare_mission_dossier", "plan": plan, "missing_information": missing_inputs,
                                 "source_results": [r.to_dict() for r in results], "external_action_executed": False,
                                 "sensitive_action_supported": False})
    if missing_inputs:
        return SkillResult(Status.PARTIAL, request_id,
                           ["Préparation suspendue : aucune donnée manquante n'a été inventée."],
                           requires_confirmation=True, next_actions=["Fournir les pièces et confirmer les champs manquants."],
                           data={"intent": "prepare_mission_dossier", "plan": plan, "missing_information": missing_inputs,
                                 "source_results": [r.to_dict() for r in results], "external_action_executed": False})
    form = fill_form(request_id=f"{request_id}-sk2", fields=list(fields),
                     data_sources={"session": fields}, required=list(fields))
    if form.status != Status.SUCCESS:
        return SkillResult(form.status, request_id, form.warnings, requires_confirmation=True,
                           next_actions=form.next_actions,
                           data={"intent": "prepare_mission_dossier", "plan": plan, "form_result": form.to_dict(),
                                 "external_action_executed": False})
    if output_path is None:
        return SkillResult(Status.NEEDS_CONFIRMATION, request_id,
                           ["Les données sont disponibles, mais le chemin de sortie du brouillon doit être défini."],
                           requires_confirmation=True, data={"intent": "prepare_mission_dossier", "plan": plan,
                                                             "form_result": form.to_dict(), "external_action_executed": False})
    generated = generate_document(request_id=f"{request_id}-sk5", document_type="docx", output_path=output_path,
                                  title="Brouillon — ordre de mission", sections=fields, required_fields=list(fields))
    status = generated.status
    return SkillResult(status, request_id, generated.warnings, requires_confirmation=False,
                       next_actions=["Relire et valider le brouillon avant toute utilisation."],
                       data={"intent": "prepare_mission_dossier", "plan": plan, "generated_document": generated.to_dict(),
                             "external_action_executed": False})
