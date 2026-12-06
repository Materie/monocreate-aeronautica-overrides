"""SPDX-License-Identifier: GPL-3.0-only. See NOTICE.txt and COPYING; no warranty."""
from pathlib import Path
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gpl_pack_build", ROOT / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class GplPackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / "build").mkdir(exist_ok=True)

    def test_recipe_behavior_and_conditions(self):
        recipe = json.loads((ROOT / builder.RECIPE).read_bytes())
        self.assertEqual(recipe["type"], "create:compacting")
        self.assertEqual(recipe["heat_requirement"], "heated")
        self.assertEqual(recipe["ingredients"], [{"tag": "c:sweet_dough"}, {"tag": "c:cane_syrup_bottle"}])
        self.assertEqual(recipe["results"], [{"count": 8, "item": {"id": "rusticdelight:syrup_cookie"}}])
        self.assertEqual(recipe["neoforge:conditions"], [
            {"type": "neoforge:mod_loaded", "modid": "create"},
            {"type": "neoforge:mod_loaded", "modid": "rusticdelight"},
            {"type": "createfood:enabled", "id": "rusticdelight:syrup_cookie"}])
        self.assertEqual(len(recipe["fabric:load_conditions"]), 2)
        self.assertNotIn("hearthandharvest:syrup_bottle", json.dumps(recipe))

    def test_full_license_and_dated_change_notice(self):
        self.assertEqual(builder.sha((ROOT / "COPYING").read_bytes()), builder.UPSTREAM["local_copying_sha256"])
        notice = (ROOT / "NOTICE.txt").read_text(encoding="utf-8")
        for text in ("average_anime", "2026-11-22", "GPL-3.0-only", "WITHOUT ANY WARRANTY", "-source.zip"):
            self.assertIn(text, notice)

    def test_archives_include_only_declared_source_and_data(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            output = Path(directory)
            (output / "stale-copied-resource.json").write_text("{}")
            with self.assertRaises(ValueError):
                builder.build(output)
            self.assertEqual(len(list(output.iterdir())), 1)
            output = output / 'empty'
            pack, source = builder.build(output)
            for path, expected in ((pack, builder.PACK_FILES), (source, builder.SOURCE_FILES)):
                with zipfile.ZipFile(path) as archive:
                    self.assertEqual(set(archive.namelist()), set(expected))
                    for name in expected:
                        self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
                    self.assertNotIn("stale-copied-resource.json", archive.namelist())
                    self.assertFalse(any(name.endswith((".jar", ".class")) for name in archive.namelist()))

    def test_source_bundle_rebuilds_without_instance_or_upstream(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            temporary = Path(directory)
            pack, source = builder.build(temporary / "first")
            unpacked = temporary / "standalone"
            unpacked.mkdir()
            with zipfile.ZipFile(source) as archive:
                self.assertEqual(set(archive.namelist()), set(builder.SOURCE_FILES))
                archive.extractall(unpacked)
            output = temporary / "rebuilt"
            subprocess.run([sys.executable, "-B", str(unpacked / "build.py"), "--output", str(output)],
                           check=True, cwd=unpacked, capture_output=True, text=True)
            self.assertEqual(pack.read_bytes(), (output / pack.name).read_bytes())
            self.assertEqual(source.read_bytes(), (output / source.name).read_bytes())
            # The actual preferred JSON is editable; building does not require a signature,
            # an upstream download, or the optional maintainer transformation verification.
            editable = unpacked / builder.RECIPE
            recipe = json.loads(editable.read_bytes())
            recipe["results"][0]["count"] = 9
            editable.write_text(json.dumps(recipe), encoding="utf-8")
            output = temporary / 'edited-build'
            subprocess.run([sys.executable, "-B", str(unpacked / "build.py"), "--output", str(output)],
                           check=True, cwd=unpacked, capture_output=True, text=True)
            with zipfile.ZipFile(output / pack.name) as archive:
                self.assertEqual(json.loads(archive.read(builder.RECIPE))["results"][0]["count"], 9)

    def test_optional_installed_upstream_verification(self):
        jar = ROOT.parents[1] / "minecraft/mods" / builder.UPSTREAM["jar_filename"]
        if not jar.is_file():
            self.skipTest("Optional installed upstream JAR not present; standalone build is unaffected")
        builder.verify_upstream(jar)


if __name__ == "__main__":
    unittest.main()
