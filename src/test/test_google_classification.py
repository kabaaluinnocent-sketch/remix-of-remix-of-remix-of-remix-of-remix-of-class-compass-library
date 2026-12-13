import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("classify_google", ROOT / "scripts/classify-google-documents.py")
classifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(classifier)


def item(title="", description="Primary Four — Mathematics"):
    return {"title": title, "description": description, "price": "", "pdfUrl": "https://drive.google.com/file/d/example/view"}


class GoogleClassificationTest(unittest.TestCase):
    def test_class_and_resource_type_come_from_source_category(self):
        result = classifier.classify("p4-past-papers", item())
        self.assertEqual((result["class"], result["resourceType"], result["subject"]), ("P4", "Past Papers", "Mathematics"))
        self.assertEqual(result["placement"], "class_resource_subject")
        self.assertEqual(result["fallbackRoute"], "/more/p4-past-papers")

    def test_description_combined_social_students_label_is_not_split(self):
        result = classifier.classify("p4-notes", item(description="Primary Four — Social Studies With Religious Education"))
        self.assertEqual(result["subject"], "Social Studies")
        self.assertEqual(result["subjectSource"], "description")

    def test_title_is_used_only_when_description_has_no_subject_label(self):
        result = classifier.classify("alevel-general", item("A Level Biology Notes", "A-Level (All Classes)"))
        self.assertEqual(result["subject"], "Biology")
        self.assertEqual(result["subjectSource"], "title")
        self.assertEqual(result["placement"], "class_resource_fallback")

    def test_underscored_title_can_supply_one_clear_subject(self):
        result = classifier.classify("general", item("A Modern Dictionary of Geography_2", "General"))
        self.assertEqual(result["subject"], "Geography")
        self.assertEqual(result["subjectSource"], "title")

    def test_multiple_title_subjects_use_fallback_instead_of_guessing(self):
        result = classifier.classify("p4-past-papers", item("P4 Mathematics and English examination", "Primary Four"))
        self.assertIsNone(result["subject"])
        self.assertEqual(result["placement"], "subject_fallback")
        self.assertEqual(result["destination"], "P4 → Past Papers → Mixed or Unspecified Subjects")

    def test_explicit_other_subjects_label_does_not_guess_from_title(self):
        result = classifier.classify("s4", item("S4 Mathematics", "Senior Four — Other Subjects"))
        self.assertIsNone(result["subject"])
        self.assertEqual(result["subjectSource"], "fallback")

    def test_unknown_class_and_subject_use_general_fallback(self):
        result = classifier.classify("general", item("General revision booklet", "General"))
        self.assertEqual(result["placement"], "general_fallback")
        self.assertIsNone(result["fallbackRoute"])

    def test_current_catalog_exactly_matches_retained_audit(self):
        report = classifier.build_report(
            ROOT / "src/data/new-documents",
            ROOT / ".lovable/audits/google-prune-20261213/audit-results.json.gz",
            expected_total=4402,
            expected_available=4398,
            expected_review=4,
        )
        self.assertEqual(len(report["documents"]), 4402)
        self.assertEqual(sum(report["placements"].values()), 4402)
        self.assertEqual(sum(report["subjects"].values()), 4402)
        self.assertTrue(report["dryRun"])
        self.assertFalse(report["catalogModified"])

    def test_changed_catalog_is_rejected(self):
        temporary = ROOT / ".lovable/test-google-classification-catalog"
        temporary.mkdir(parents=True, exist_ok=True)
        try:
            (temporary / "p4.json").write_text(json.dumps([item()]))
            with self.assertRaisesRegex(ValueError, "Catalog differs"):
                classifier.build_report(temporary, ROOT / ".lovable/audits/google-prune-20261213/audit-results.json.gz")
        finally:
            (temporary / "p4.json").unlink(missing_ok=True)
            temporary.rmdir()


if __name__ == "__main__":
    unittest.main()
