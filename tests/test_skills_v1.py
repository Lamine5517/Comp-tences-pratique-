import tempfile
import unittest
from pathlib import Path

from docx import Document

from copilote_admin.assistant import prepare_mission_dossier
from copilote_admin.contracts import Status
from copilote_admin.skills.document_reader import read_document
from copilote_admin.skills.form_filler import fill_form
from copilote_admin.skills.office_generator import generate_document


class SK1DocumentReaderTests(unittest.TestCase):
    def test_reads_utf8_text_and_extracts_requested_literal(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.txt"
            source.write_text("Objet : Mission de terrain\nDestination : Matam", encoding="utf-8")
            result = read_document(source, request_id="sk1-001", fields=["Destination"])
        self.assertEqual(result.status, Status.SUCCESS)
        self.assertEqual(result.data["extracted_fields"][0]["matches"], ["Destination : Matam"])

    def test_ocr_is_never_silently_claimed(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "scan.txt"
            source.write_text("", encoding="utf-8")
            result = read_document(source, request_id="sk1-002", ocr=True)
        self.assertEqual(result.status, Status.PARTIAL)
        self.assertIn("OCR non disponible", result.warnings[0])


class SK2FormFillerTests(unittest.TestCase):
    def test_priority_uses_session_value(self):
        result = fill_form(request_id="sk2-001", fields=["nom"],
                           data_sources={"session": {"nom": "DIALLO"}, "document": {"nom": "FALL"}})
        self.assertEqual(result.data["fields_filled"]["nom"], "DIALLO")
        self.assertEqual(result.status, Status.SUCCESS)

    def test_conflicting_values_in_same_source_remain_pending(self):
        result = fill_form(request_id="sk2-002", fields=["date_naissance"],
                           data_sources={"document": {"birth_date": "1990-01-01", "date_of_birth": "1991-01-01"}})
        self.assertEqual(result.status, Status.NEEDS_CONFIRMATION)
        self.assertEqual(result.data["fields_pending"], ["date_naissance"])
        self.assertEqual(len(result.data["fields_ambiguous"]), 1)

    def test_history_is_suggestion_only(self):
        result = fill_form(request_id="sk2-003", fields=["email"], data_sources={"history": {"email": "user@example.test"}})
        self.assertEqual(result.data["fields_filled"], {})
        self.assertEqual(result.data["suggestions_only"]["email"], "user@example.test")


class SK5OfficeGeneratorTests(unittest.TestCase):
    def test_generates_docx_and_file_can_be_reopened(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "mission.docx"
            result = generate_document(request_id="sk5-001", document_type="docx", output_path=output,
                                       title="Ordre de mission", sections={"Objet": "Mission de test"},
                                       required_fields=["Objet"])
            reopened = Document(output)
        self.assertEqual(result.status, Status.SUCCESS)
        self.assertEqual(reopened.paragraphs[0].text, "Ordre de mission")

    def test_generates_xlsx(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "mission.xlsx"
            result = generate_document(request_id="sk5-003", document_type="xlsx", output_path=output,
                                       title="Suivi", sections={"Budget": "100000 FCFA"})
            workbook = load_workbook(output)
        self.assertEqual(result.status, Status.SUCCESS)
        self.assertEqual(workbook.active["A3"].value, "Budget")

    def test_missing_required_field_blocks_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "should-not-exist.docx"
            result = generate_document(request_id="sk5-002", document_type="docx", output_path=output,
                                       title="Ordre de mission", sections={}, required_fields=["Destination"])
            self.assertFalse(output.exists())
        self.assertEqual(result.status, Status.NEEDS_CONFIRMATION)


class SK8AssistantTests(unittest.TestCase):
    def test_missing_source_information_returns_partial_without_invention(self):
        result = prepare_mission_dossier(request_id="sk8-001", request_text="Prépare un dossier de mission")
        self.assertEqual(result.status, Status.PARTIAL)
        self.assertTrue(result.data["missing_information"])
        self.assertFalse(result.data["external_action_executed"])

    def test_ambiguous_request_requests_clarification(self):
        result = prepare_mission_dossier(request_id="sk8-002", request_text="Fais le nécessaire")
        self.assertEqual(result.status, Status.NEEDS_CONFIRMATION)
        self.assertEqual(result.data["intent"], "ambiguous")

    def test_failed_document_reader_stops_orchestration(self):
        result = prepare_mission_dossier(request_id="sk8-004", request_text="Prépare un dossier de mission",
                                         documents=["/path/that/does/not/exist"],
                                         mission_fields={"objet": "Mission de test"})
        self.assertEqual(result.status, Status.FAILED)
        self.assertFalse(result.data["external_action_executed"])

    def test_complete_confirmed_data_generates_draft_only(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "ordre.docx"
            source = Path(directory) / "ordre-source.txt"
            source.write_text("Document fictif de test", encoding="utf-8")
            fields = {"missionnaire": "Personne fictive", "objet": "Mission de test", "destination": "Matam",
                      "dates": "2026-01-10 au 2026-01-12", "transport": "Véhicule de service"}
            result = prepare_mission_dossier(request_id="sk8-005", request_text="Prépare un dossier de mission",
                                             documents=[str(source)], mission_fields=fields, output_path=output)
            self.assertEqual(result.status, Status.SUCCESS)
            self.assertTrue(output.exists())
            self.assertFalse(result.data["external_action_executed"])

    def test_sensitive_request_never_executes_external_action(self):
        result = prepare_mission_dossier(request_id="sk8-003", request_text="Prépare le dossier de mission et envoie-le")
        self.assertEqual(result.status, Status.NEEDS_CONFIRMATION)
        self.assertTrue(result.requires_confirmation)
        self.assertFalse(result.data["external_action_executed"])


if __name__ == "__main__":
    unittest.main()
