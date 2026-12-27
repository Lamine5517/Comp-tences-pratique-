"""SK1 — extraction prudente de documents (prototype V1)."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from copilote_admin.contracts import SkillResult, Status

SUPPORTED = {".txt", ".md", ".csv", ".json", ".docx", ".pdf"}


def read_document(source: str | Path, *, request_id: str, mode: str = "extract",
                  fields: list[str] | None = None, max_bytes: int = 10_000_000,
                  ocr: bool = False) -> SkillResult:
    path = Path(source)
    if mode not in {"summary", "extract", "classify", "instructions"}:
        raise ValueError("Mode SK1 non pris en charge")
    if not path.is_file():
        return SkillResult(Status.FAILED, request_id, ["Fichier introuvable ou inaccessible."], data={"source": path.name})
    if path.stat().st_size > max_bytes:
        return SkillResult(Status.FAILED, request_id, ["Fichier supérieur à la limite autorisée."], data={"source": path.name})
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        return SkillResult(Status.FAILED, request_id, [f"Format non pris en charge dans le prototype : {suffix or 'sans extension'}."], data={"source": path.name})
    if ocr:
        return SkillResult(Status.PARTIAL, request_id, ["OCR non disponible dans cette version ; aucun texte n'a été inventé."], data={"source": path.name, "ocr": "not_implemented"})
    try:
        page_count = None
        if suffix in {".txt", ".md"}:
            text = path.read_text(encoding="utf-8-sig")
        elif suffix == ".csv":
            with path.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
            text = json.dumps(rows, ensure_ascii=False, indent=2)
        elif suffix == ".json":
            parsed = json.loads(path.read_text(encoding="utf-8-sig"))
            text = json.dumps(parsed, ensure_ascii=False, indent=2)
        elif suffix == ".docx":
            from docx import Document
            doc = Document(path)
            text = "\n".join(p.text for p in doc.paragraphs)
            text += "\n" + "\n".join(" | ".join(c.text for c in row.cells) for table in doc.tables for row in table.rows)
        else:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            page_count = len(reader.pages)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:
        return SkillResult(Status.FAILED, request_id, [f"Lecture impossible : {type(exc).__name__}."], data={"source": path.name})
    normalized = text.strip()
    extracted = []
    for field_name in fields or []:
        # Extraction littérale et volontairement prudente : aucune interprétation implicite.
        matches = [line.strip() for line in normalized.splitlines() if field_name.casefold() in line.casefold()]
        extracted.append({"name": field_name, "matches": matches, "confidence": 1.0 if len(matches) == 1 else 0.0, "needs_review": len(matches) != 1})
    warnings = []
    if not normalized:
        warnings.append("Aucun texte exploitable détecté ; document vide ou potentiellement scanné.")
    if suffix == ".pdf":
        warnings.append("L'extraction PDF ne remplace pas une revue humaine, notamment pour les tableaux et documents financiers.")
    if suffix in {".docx", ".pdf"}:
        warnings.append("Les zones complexes, images et éléments de mise en page peuvent ne pas être restitués intégralement.")
    if mode == "classify":
        classification = suffix.lstrip(".") or "inconnu"
    else:
        classification = None
    data: dict[str, Any] = {"source": path.name, "type": suffix, "page_count": page_count,
                            "language": "und", "text": normalized, "extracted_fields": extracted,
                            "character_count": len(normalized), "classification": classification}
    return SkillResult(Status.SUCCESS if normalized else Status.PARTIAL, request_id, warnings, data=data)
