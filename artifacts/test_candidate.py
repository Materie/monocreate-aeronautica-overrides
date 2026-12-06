"""Locally authored offline candidate checks, 2026-11-24. MIT; see LICENSE."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import build

ROOT = Path(__file__).resolve().parent


class CandidateTests(unittest.TestCase):
    def test_exact_source_hashes_and_paths(self):
        plan, files = build.inputs()
        self.assertTrue(files)
        self.assertEqual(set(plan["source_sha256"]), set(files))

    def test_policy_resources(self):
        plan, files = build.inputs()
        resources = {name: files[src] for name, src in plan["pack_files"].items() if name.startswith("data/")}
        policy = json.loads(files["POLICY.json"])
        self.assertEqual(set(resources), set(policy["resource_sha256"]))
        for name, data in resources.items():
            self.assertEqual(build.sha(data), policy["resource_sha256"][name])
        if policy["component"] == "recipe-raid":
            recipes = [n for n in resources if "/recipe/" in n]
            self.assertEqual(len(recipes), 47)
            for name in recipes:
                self.assertEqual(json.loads(resources[name]), {"neoforge:conditions": [{"type": "neoforge:false"}]})
            self.assertEqual(json.loads(resources["data/minecraft/tags/function/load.json"]),
                             {"replace": False, "values": ["monocreate_temporary_gates:load"]})
            lines = resources["data/monocreate_temporary_gates/function/load.mcfunction"].decode().splitlines()
            self.assertEqual([s for s in lines if s.strip() and not s.startswith("#")], ["gamerule disableRaids true"])
        else:
            tables = {n: json.loads(d) for n, d in resources.items() if "/loot_table/items/" in n}
            self.assertEqual(len(tables), 46)
            self.assertEqual(sum(t == {"pools": []} for t in tables.values()), 32)
            for table in tables.values():
                if table != {"pools": []}:
                    main = [p for p in table["pools"] if p.get("name") == "main"]
                    self.assertEqual(len(main), 1)
                    self.assertEqual(main[0]["conditions"][-1], {"condition": "minecraft:random_chance", "chance": 0.001})
            for method in ("campfire", "furnace", "smoker"):
                self.assertEqual(json.loads(resources[f"data/artifacts/recipe/eternal_steak_{method}.json"]),
                                 {"neoforge:conditions": [{"type": "neoforge:false"}]})
            self.assertEqual(json.loads(resources["data/monocreate/tags/item/permanently_excluded.json"]),
                             {"replace": True, "values": ["artifacts:eternal_steak", "artifacts:everlasting_beef"]})
            required = json.loads(files["REQUIRED-SETTINGS.json"])
            self.assertEqual(len(required["temporary_false_loot_sections"]), 31)
            self.assertEqual(len(required["all_false_loot_sections"]), 33)
            self.assertEqual(required["permanent_food_settings"], {
                "everlasting_beef": {"enabled": False, "generateAsLoot": False, "dropRate": 0.0},
                "eternal_steak": {"enabled": False, "generateAsLoot": False}})
            self.assertEqual(set(required["all_false_loot_sections"]),
                             set(required["temporary_false_loot_sections"]) | set(required["permanent_food_settings"]))

    def test_archives_exact_allowlist_and_repeatability(self):
        plan, files = build.inputs()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = build.build(root / "a")
            second = build.build(root / "b")
            for a, b in zip(first, second):
                self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(first[0]) as archive:
                self.assertEqual(len(archive.namelist()), len(plan["pack_files"]))
                self.assertEqual(set(archive.namelist()), set(plan["pack_files"]))
                for name, src in plan["pack_files"].items():
                    self.assertEqual(archive.read(name), files[src])
            with zipfile.ZipFile(first[1]) as archive:
                self.assertEqual(set(archive.namelist()), set(files) | {"EXPORT.json"})

    def test_unsafe_paths_rejected(self):
        for name in ("../private", "/private", "C:/private", "a\\b", "a/../b", ""):
            with self.assertRaises(ValueError):
                build.safe(name)

    def test_changed_source_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "EXPORT.json").write_text(json.dumps({"source_sha256": {"LICENSE": "wrong"}}))
            (root / "LICENSE").write_text("changed")
            with patch.object(build, "ROOT", root), self.assertRaises(ValueError):
                build.inputs()


if __name__ == "__main__":
    unittest.main()
