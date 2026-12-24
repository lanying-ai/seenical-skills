import json
import unittest
from pathlib import Path


API = Path(__file__).resolve().parents[1] / "skills/seenical-api"


class LocalLoopTest(unittest.TestCase):
    def test_local_operations_keep_hosted_contracts_unchanged(self):
        runtime = json.loads((API / ".seenical/runtime.json").read_text())
        self.assertNotIn("references/api/local-loop.json", runtime["tools_files"])
        hosted = {tool["tool_id"]: tool for name in runtime["tools_files"]
                  for tool in json.loads((API / name).read_text())["tools"]}
        local = {tool["tool_id"]: tool for tool in
                 json.loads((API / "references/api/local-loop.json").read_text())["tools"]}

        create = local["seenical.plan.create"]
        original = hosted["seenical.plan.create"]
        self.assertEqual(original["request"], create["request"])
        self.assertEqual(original["parameters"]["required"], create["parameters"]["required"])
        self.assertFalse(create["parameters"]["additionalProperties"])
        base = {name: {k: v for k, v in spec.items() if k != "description"}
                for name, spec in original["parameters"]["properties"].items()}
        local_fields = create["parameters"]["properties"].copy()
        choice = local_fields.pop("loop_model")
        self.assertEqual(["none", "cycle"], base.pop("cycle_type")["enum"])
        self.assertEqual(["none"], local_fields.pop("cycle_type")["enum"])
        self.assertEqual(base, local_fields)
        self.assertEqual({"vendor", "model"}, set(choice["required"]))
        self.assertFalse(choice["additionalProperties"])

        update = local["seenical.plan.update"]
        self.assertEqual(hosted["seenical.plan.update"]["request"], update["request"])
        fields = {"task_id", "article_prompt", "expected_article_prompt"}
        titles = {"task_id", "keywords", "expected_keywords"}
        params = update["parameters"]
        self.assertIn("cycle", params["properties"]["cycle_type"]["enum"])
        publication = {"task_id", "expected_publication"}
        model = {"task_id", "loop_model", "expected_plan_revision"}
        self.assertEqual([fields, titles, publication, model], [set(option["required"]) for option in params["oneOf"]])
        self.assertEqual(choice, params["properties"]["loop_model"])
        self.assertEqual({"type": "integer", "minimum": 0}, params["properties"]["expected_plan_revision"])
        for option in params["oneOf"]:
            if "expected_publication" in option["required"]:
                continue
            self.assertEqual(3, option["maxProperties"])
        expected = params["properties"]["expected_publication"]
        self.assertEqual({"auto_deploy", "site_id_list", "target_dir", "publish_language"}, set(expected["required"]))
        self.assertFalse(expected["additionalProperties"])
        self.assertEqual(0, expected["properties"]["revision"]["minimum"])
        cycle = params["oneOf"][2]
        for key in ("loop_model", "expected_plan_revision"):
            self.assertFalse(cycle["properties"][key])
            self.assertNotIn(key, hosted["seenical.plan.update"]["parameters"]["properties"])
        checks = cycle["if"]["anyOf"]
        self.assertEqual(["cycle_type", "article_language", "publish_language"],
                         [check["required"][0] for check in checks])
        self.assertEqual("cycle", checks[0]["properties"]["cycle_type"]["const"])
        self.assertEqual(["revision"], cycle["then"]["properties"]["expected_publication"]["required"])
        self.assertNotIn("expected_publication", hosted["seenical.plan.update"]["parameters"]["properties"])
        self.assertEqual("string", params["properties"]["expected_keywords"]["type"])
        self.assertNotIn("expected_keywords", hosted["seenical.plan.update"]["parameters"]["properties"])
        self.assertFalse(update["parameters"]["additionalProperties"])

        schedule = local["seenical.plan.schedule"]
        self.assertEqual(hosted["seenical.plan.schedule"]["request"], schedule["request"])
        params = schedule["parameters"]
        self.assertEqual("on", params["if"]["properties"]["schedule"]["const"])
        self.assertEqual(["expected_revision"], params["then"]["required"])
        self.assertEqual(0, params["properties"]["expected_revision"]["minimum"])
        self.assertFalse(params["else"]["properties"]["expected_revision"])
        self.assertNotIn("expected_revision", hosted["seenical.plan.schedule"]["parameters"]["properties"])

        run = local["seenical.plan.run"]
        self.assertEqual(hosted["seenical.plan.run"]["request"], run["request"])
        self.assertEqual({"task_id", "expected_run_revision", "expected_reference_document_ids"},
                         set(run["parameters"]["required"]))
        self.assertEqual("array", run["parameters"]["properties"]["expected_reference_document_ids"]["type"])
        self.assertNotIn("expected_reference_document_ids", hosted["seenical.plan.run"]["parameters"]["properties"])
        self.assertEqual(0, run["parameters"]["properties"]["expected_run_revision"]["minimum"])
        self.assertNotIn("expected_run_revision", hosted["seenical.plan.run"]["parameters"]["properties"])
        self.assertFalse(run["parameters"]["additionalProperties"])

        download = local["seenical.plan_run.download"]
        self.assertNotIn(download["tool_id"], hosted)
        self.assertEqual({"method": "GET", "path": "/app/grow_ai/download_task_run_result",
                          "arguments": "query"}, download["request"])
        self.assertEqual(["task_run_id"], download["parameters"]["required"])
        self.assertEqual(["location"], download["result_fields"])
