"""Independent local test code: MIT. Covered JSON files remain MPL-2.0."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tide_release_build", ROOT / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
APPROVED_NOTES_SHA256 = "1e3b7271a82b0b8ff17c80a1cf1b73594764be32d0a2af26403acd7c6ba985a7"
DEFAULTED_KEYS = {
    "journal.description.tide.coelacanth", "journal.description.tide.midas_fish",
    "item.tide.enchanted_pocket_watch.desc", "text.tide.rod_tooltip.midas_bonus",
    "text.tide.rod_tooltip.village_bonus", "advancements.tide.freeze_coelacanth.title",
    "advancements.tide.freeze_coelacanth.description",
}


class TideCompatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / "build").mkdir(exist_ok=True)

    def test_preferred_files_and_explicit_license_scope(self):
        builder.validate_sources()
        scope = builder.read_json(ROOT / "FILE-LICENSES.json")
        self.assertEqual(len(scope["covered_source_files"]), 3)
        self.assertEqual(scope["covered_license"], "MPL-2.0")
        self.assertEqual(scope["independent_local_license"], "MIT")
        self.assertEqual(builder.sha((ROOT / "LICENSES/MPL-2.0.txt").read_bytes()), builder.UPSTREAM["license_sha256"])
        notice = (ROOT / "NOTICE.txt").read_text(encoding="utf-8")
        for term in ("Lightning64", "2.1.1", "Source Code Form", "Mozilla Public", "source.zip"):
            self.assertIn(term, notice)
        self.assertIn("not an extra", notice)
        self.assertIn("does not restrict downstream", notice)

    def test_only_exactly_approved_eel_text_ships(self):
        raw = (ROOT / "src/client" / builder.LANG).read_bytes()
        self.assertEqual(builder.sha(raw), APPROVED_NOTES_SHA256)
        notes = json.loads(raw)
        self.assertEqual(set(notes), builder.NOTE_KEYS)
        self.assertFalse(DEFAULTED_KEYS & set(notes))
        for value in notes.values():
            for phrase in ("MonoCreate", "planned", "temporarily", "Danger", "more potent far from safety"):
                self.assertNotIn(phrase, value)

    def test_empty_and_disabled_stubs(self):
        self.assertEqual(builder.read_json(ROOT / "src/game" / builder.WATCH),
                         {"neoforge:conditions": [{"type": "neoforge:false"}]})
        self.assertEqual(builder.read_json(ROOT / "src/game" / builder.EEL_TAG), {"replace": True, "values": []})

    def test_ordinary_nonempty_bonus_rewards_remain(self):
        gold = builder.read_json(ROOT / "src/game" / builder.GOLD)["pools"][0]
        village = builder.read_json(ROOT / "src/game" / builder.VILLAGE)["pools"][0]
        self.assertEqual(len(gold["entries"]), 4)
        self.assertEqual(len(village["entries"]), 8)
        self.assertEqual(sum(e.get("weight", 1) for e in gold["entries"]), 230)
        self.assertEqual(sum(e.get("weight", 1) for e in village["entries"]), 282)
        for name, pool in ((builder.GOLD, gold), (builder.VILLAGE, village)):
            self.assertEqual(pool["rolls"], 1)
            self.assertFalse(pool.get("conditions"))
            self.assertTrue(all(e["name"] not in builder.REMOVALS[name] for e in pool["entries"]))

    def test_explicit_archive_boundaries_and_notices(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            output = Path(directory)
            (output / "uncleared-old-data.json").write_text("{}")
            with self.assertRaises(ValueError):
                builder.build(output)
            self.assertEqual(len(list(output.iterdir())), 1)
            output = output / 'empty'
            game, client, source = builder.build(output)
            for target, expected in (
                    (game, {*builder.GAME_FILES, *builder.COMMON_FILES}),
                    (client, {*builder.CLIENT_FILES, *builder.COMMON_FILES}),
                    (source, set(builder.SOURCE_FILES))):
                with zipfile.ZipFile(target) as archive:
                    self.assertEqual(set(archive.namelist()), expected)
                    self.assertEqual(len(archive.namelist()), len(set(archive.namelist())))
                    self.assertEqual(archive.read("LICENSES/MPL-2.0.txt"), (ROOT / "LICENSES/MPL-2.0.txt").read_bytes())
                    self.assertFalse(any(n.startswith(("docs/", "build/")) or n.endswith((".jar", ".class", ".nbt", ".png", ".ogg")) for n in archive.namelist()))
            self.assertEqual(len(builder.SOURCE_FILES), 17)

    def test_standalone_source_rebuild_and_edit(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            temporary = Path(directory)
            first = builder.build(temporary / "first")
            standalone = temporary / "standalone"
            standalone.mkdir()
            with zipfile.ZipFile(first[2]) as archive:
                self.assertEqual(set(archive.namelist()), set(builder.SOURCE_FILES))
                archive.extractall(standalone)
            output = temporary / "rebuilt"
            subprocess.run([sys.executable, "-B", str(standalone / "build.py"), "--output", str(output)],
                           check=True, cwd=standalone, capture_output=True, text=True)
            for original in first:
                self.assertEqual(original.read_bytes(), (output / original.name).read_bytes())
            # Direct source edits need no JAR, instance, network, signing key or Python prose constant.
            editable = standalone / "src/client" / builder.LANG
            notes = json.loads(editable.read_bytes())
            key = sorted(builder.NOTE_KEYS)[0]
            notes[key] += " [local test edit]"
            editable.write_text(json.dumps(notes), encoding="utf-8")
            output = temporary / 'edited-build'
            subprocess.run([sys.executable, "-B", str(standalone / "build.py"), "--output", str(output)],
                           check=True, cwd=standalone, capture_output=True, text=True)
            with zipfile.ZipFile(output / builder.CLIENT_NAME) as archive:
                self.assertTrue(json.loads(archive.read(builder.LANG))[key].endswith("[local test edit]"))

    def test_unsafe_source_is_rejected_before_output(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            temporary = Path(directory)
            clone = temporary / "clone"
            for name in builder.SOURCE_FILES:
                path = clone / name
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, path)
            lang_file = clone / "src/client" / builder.LANG
            notes = json.loads(lang_file.read_bytes())
            notes["text.tide.rod_tooltip.midas_bonus"] = "unapproved future override"
            lang_file.write_text(json.dumps(notes), encoding="utf-8")
            with patch.object(builder, "ROOT", clone):
                with self.assertRaises(ValueError):
                    builder.build(temporary / "must-not-exist")
            self.assertFalse((temporary / "must-not-exist").exists())

    def test_disabling_old_notes_is_needed_for_default_fallback(self):
        # Simulated language-map merge, not a Minecraft UI/runtime test.
        default = {k: "installed mod default" for k in DEFAULTED_KEYS | builder.NOTE_KEYS}
        legacy = {k: "old override" for k in DEFAULTED_KEYS | builder.NOTE_KEYS}
        current = builder.read_json(ROOT / "src/client" / builder.LANG)
        layered = {**default, **legacy, **current}
        clean = {**default, **current}
        for key in DEFAULTED_KEYS:
            self.assertEqual(layered[key], "old override")
            self.assertEqual(clean[key], "installed mod default")
        self.assertIn("disabled/replaced", (ROOT / "RELEASE-NOTES.md").read_text())

    def test_optional_local_upstream_and_installed_comparison(self):
        game = ROOT.parents[1] / "minecraft"
        jar = game / "mods" / builder.UPSTREAM["jar_filename"]
        if not jar.is_file():
            self.skipTest("Optional maintainer environment absent; standalone build remains supported")
        before = builder.protected_snapshot(game)
        builder.verify_upstream(jar)
        comparison = builder.compare_installed(game)
        self.assertEqual(comparison["gameplay_data_files_identical"], 4)
        self.assertEqual(set(comparison["omitted_local_override_keys"]), DEFAULTED_KEYS)
        self.assertEqual(builder.protected_snapshot(game), before)

    def test_no_install_or_selection_option(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "build.py"), "--install"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unrecognized arguments", result.stderr)


if __name__ == "__main__":
    unittest.main()
