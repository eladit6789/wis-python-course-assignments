from io import BytesIO
import unittest

from docx import Document

from app import app
import test_hbs


class ExperimentBuilderTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.experiment = {
            "format": "labprotocol-experiment", "version": 1,
            "name": "Reporter experiment", "background": "Background text",
            "aim": "Measure reporter", "method": "Overall plan", "steps": []
        }

    def transfection_step(self, method):
        source = test_hbs.HbsRouteTests()
        source.setUp()
        form = {
            **source.form, "stage": "generate_protocol",
            "jetpei_diluent_per_tube_24_well_plate": "14"
        }
        response = self.client.post(f"/transfection/{method}", data=form)
        self.assertIn(b"Download Word document", response.data)
        parser = test_hbs.HiddenFormParser()
        parser.feed(response.get_data(as_text=True))
        fields = next(form for form in parser.forms
                      if ("stage", "download_docx") in form)
        return {
            "id": method, "type": "transfection", "method": method,
            "fields": [list(pair) for pair in fields
                       if pair[0] not in ("stage", "action")]
        }

    def test_all_transfections_export_with_custom_steps_in_order(self):
        for method in ("hbs", "jetprime", "lipofectamine", "jetpei"):
            with self.subTest(method=method):
                self.experiment["steps"] = [
                    {"id": "before", "type": "custom", "name": "Lysis",
                     "instructions": "User lysis instructions"},
                    self.transfection_step(method),
                    {"id": "after", "type": "custom", "name": "RNA isolation",
                     "instructions": "User RNA instructions"}
                ]
                self.assertEqual(self.client.post(
                    "/experiment/validate", json=self.experiment
                ).status_code, 200)
                response = self.client.post("/experiment/download", json=self.experiment)
                self.assertEqual(response.status_code, 200)
                document = Document(BytesIO(response.data))
                paragraphs = [paragraph.text for paragraph in document.paragraphs]
                text = "\n".join(paragraphs)
                tables = "\n".join(cell.text for table in document.tables
                                   for row in table.rows for cell in row.cells)
                for value in ("Reporter experiment", "Background text", "Measure reporter",
                              "Overall plan", "User lysis instructions", "User RNA instructions",
                              "confirm compatibility", "HBS example"):
                    self.assertIn(value, text)
                self.assertLess(text.index("User lysis instructions"), text.index("HBS example"))
                self.assertLess(text.index("HBS example"), text.index("User RNA instructions"))
                self.assertIn("Firefly", tables)
                self.assertIn("WT", tables)
                if method == "hbs":
                    self.assertIn("203.9", tables)
                    self.assertIn("Confirm before use", text)

    def test_empty_optional_sections_are_omitted_from_word_document(self):
        self.experiment["steps"] = [
            {"id": "a", "type": "custom", "name": "PCR",
             "instructions": "User instructions"}
        ]
        for field, heading in (("background", "Background"), ("aim", "Aim"),
                               ("method", "Overall method")):
            with self.subTest(field=field):
                experiment = {**self.experiment, field: "  \n  "}
                response = self.client.post("/experiment/download", json=experiment)
                self.assertEqual(response.status_code, 200)
                paragraphs = [p.text for p in Document(BytesIO(response.data)).paragraphs]
                self.assertNotIn(heading, paragraphs)
                self.assertNotIn("Not specified.", paragraphs)
                for other in ("background", "aim", "method"):
                    if other != field:
                        self.assertIn(experiment[other], paragraphs)

    def test_invalid_or_incomplete_experiments_show_errors(self):
        self.assertEqual(self.client.post("/experiment/validate", json={}).status_code, 400)
        self.assertEqual(self.client.post("/experiment/download", json=self.experiment).status_code, 400)
        self.experiment["steps"] = [
            {"id": "a", "type": "custom", "name": "PCR", "instructions": ""}
        ]
        self.assertEqual(self.client.post("/experiment/validate", json=self.experiment).status_code, 200)
        response = self.client.post("/experiment/download", json=self.experiment)
        self.assertIn("enter a name and instructions", response.get_json()["error"])
        self.experiment["steps"] = [self.transfection_step("hbs")]
        self.experiment["steps"][0]["fields"] = [
            pair for pair in self.experiment["steps"][0]["fields"]
            if pair[0] != "culture_format"
        ]
        response = self.client.post("/experiment/download", json=self.experiment)
        self.assertEqual(response.status_code, 400)
        self.assertIn("Select a valid culture format", response.get_json()["error"])
        self.experiment["steps"][0]["method"] = []
        self.assertEqual(self.client.post("/experiment/validate", json=self.experiment).status_code, 400)


if __name__ == "__main__":
    unittest.main()
