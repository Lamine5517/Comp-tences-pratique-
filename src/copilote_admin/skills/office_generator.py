"""SK5 — génération de documents Office. Prototype limité à DOCX et XLSX."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from copilote_admin.contracts import SkillResult, Status


def generate_document(*, request_id: str, document_type: str, output_path: str | Path,
                      title: str, sections: dict[str, Any], required_fields: list[str] | None = None) -> SkillResult:
    kind = document_type.lower()
    target = Path(output_path)
    missing = [name for name in (required_fields or []) if name not in sections or sections[name] in (None, "")]
    if missing:
        return SkillResult(Status.NEEDS_CONFIRMATION, request_id,
                           ["Des champs obligatoires sont absents ; aucun document n'a été généré."],
                           requires_confirmation=True,
                           data={"required_fields_missing": missing, "output_path": None})
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        if kind == "docx":
            from docx import Document
            document = Document()
            document.add_heading(title, 0)
            for heading, value in sections.items():
                document.add_heading(str(heading), level=1)
                if isinstance(value, list):
                    for item in value:
                        document.add_paragraph(str(item), style="List Bullet")
                elif isinstance(value, dict):
                    table = document.add_table(rows=0, cols=2)
                    table.style = "Table Grid"
                    for key, item in value.items():
                        cells = table.add_row().cells
                        cells[0].text = str(key)
                        cells[1].text = str(item)
                else:
                    document.add_paragraph(str(value))
            document.save(target)
        elif kind == "xlsx":
            from openpyxl import Workbook
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Rapport"
            sheet.append([title])
            sheet.append([])
            for heading, value in sections.items():
                sheet.append([str(heading), str(value)])
            sheet.column_dimensions["A"].width = 32
            sheet.column_dimensions["B"].width = 72
            workbook.save(target)
        else:
            return SkillResult(Status.FAILED, request_id,
                               [f"Format {kind} non pris en charge dans le prototype SK5 (formats disponibles : DOCX, XLSX)."],
                               data={"output_path": None})
    except Exception as exc:
        return SkillResult(Status.FAILED, request_id, [f"Génération impossible : {type(exc).__name__}."], data={"output_path": None})
    return SkillResult(Status.SUCCESS, request_id,
                       data={"output_path": str(target.resolve()), "preview_path": None,
                             "validation": {"required_fields_missing": [], "warnings": ["Aperçu visuel non généré automatiquement dans cette version."],
                                            "calculations_checked": False}, "document_type": kind})
