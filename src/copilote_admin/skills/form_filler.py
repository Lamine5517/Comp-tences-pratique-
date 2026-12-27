"""SK2 — mapping de formulaires avec priorité des sources et ambiguïtés."""
from __future__ import annotations
from typing import Any
from copilote_admin.contracts import SkillResult, Status

ALIASES = {
    "nom": {"nom", "nom_famille", "last_name", "surname"},
    "prenom": {"prenom", "prénom", "first_name", "given_name"},
    "date_naissance": {"date_naissance", "birth_date", "date_of_birth", "dob"},
    "email": {"email", "courriel", "email_address"},
}
SOURCE_PRIORITY = ("session", "validated_profile", "document", "history")


def _lookup(source: dict[str, Any], field: str) -> Any:
    aliases = ALIASES.get(field, {field}) | {field}
    values = [value for key, value in source.items() if key.casefold() in {a.casefold() for a in aliases} and value not in (None, "")]
    unique = list(dict.fromkeys(str(v) for v in values))
    return unique[0] if len(unique) == 1 else (unique if unique else None)


def fill_form(*, request_id: str, fields: list[str], data_sources: dict[str, dict[str, Any]],
              required: list[str] | None = None, user_confirmed: dict[str, Any] | None = None) -> SkillResult:
    required_set = set(required or fields)
    confirmed = user_confirmed or {}
    filled: dict[str, Any] = {}
    pending: list[str] = []
    ambiguous: list[dict[str, Any]] = []
    suggestions: dict[str, Any] = {}
    warnings: list[str] = []
    for field in fields:
        explicit = _lookup(confirmed, field)
        if explicit is not None and not isinstance(explicit, list):
            filled[field] = explicit
            continue
        selected = None
        for source_name in SOURCE_PRIORITY:
            candidate = _lookup(data_sources.get(source_name, {}), field)
            if candidate is None:
                continue
            if isinstance(candidate, list):
                ambiguous.append({"field": field, "source": source_name, "values": candidate})
                selected = "ambiguous"
                break
            if source_name == "history":
                suggestions[field] = candidate
                continue
            selected = candidate
            break
        if selected == "ambiguous":
            pending.append(field)
        elif selected is None:
            pending.append(field)
        else:
            filled[field] = selected
    if ambiguous:
        warnings.append("Des valeurs contradictoires ont été détectées ; les champs concernés restent en attente.")
    missing_required = sorted(required_set.intersection(pending))
    if missing_required:
        warnings.append("Des champs obligatoires restent à renseigner ou confirmer.")
    status = Status.NEEDS_CONFIRMATION if pending else Status.SUCCESS
    return SkillResult(status, request_id, warnings, requires_confirmation=bool(pending),
                       next_actions=[f"Confirmer le champ : {name}" for name in pending],
                       data={"form_completed": not pending, "fields_filled": filled,
                             "fields_pending": pending, "fields_ambiguous": ambiguous,
                             "suggestions_only": suggestions, "required_fields_missing": missing_required})
