"""Stage two Tide packs and preferred source. Never installs, selects packs or opens worlds.

No Minecraft, JDK, network or original JAR is required for the ordinary source
build. Optional maintainer checks read explicit original/installed inputs only.
Independent local packaging code: MIT. Covered JSON: MPL-2.0; see FILE-LICENSES.json.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = "1.0.0"
GAME_NAME = f"monocreate-aeronautica-tide-gates-{VERSION}.zip"
CLIENT_NAME = f"monocreate-aeronautica-tide-notes-{VERSION}.zip"
SOURCE_NAME = f"monocreate-aeronautica-tide-compat-{VERSION}-source.zip"
WATCH = "data/tide/recipe/enchanted_pocket_watch.json"
EEL_TAG = "data/tide/tags/block/chasm_eel_can_eat.json"
GOLD = "data/tide/loot_table/gameplay/fishing/bonus_gold.json"
VILLAGE = "data/tide/loot_table/gameplay/fishing/bonus_village.json"
LANG = "assets/tide/lang/en_us.json"
GAME_FILES = ("pack.mcmeta", WATCH, EEL_TAG, GOLD, VILLAGE)
CLIENT_FILES = ("pack.mcmeta", LANG)
COMMON_FILES = ("PACKAGING-PROVENANCE.json", "LICENSE", "LICENSES/MPL-2.0.txt", "NOTICE.txt", "FILE-LICENSES.json", "UPSTREAM.json", "RELEASE-NOTES.md")
SOURCE_FILES = (*("src/game/" + n for n in GAME_FILES), *("src/client/" + n for n in CLIENT_FILES),
                *COMMON_FILES, "build.py", "test_tide_compat.py", "README.md")
NOTE_KEYS = {"journal.description.tide.chasm_eel", "item.tide.chasm_eel.desc"}
REMOVALS = {GOLD: {"minecraft:totem_of_undying", "minecraft:enchanted_golden_apple"},
            VILLAGE: {"minecraft:totem_of_undying"}}
ZIP_DATE = (2026, 11, 23, 0, 0, 0)
UPSTREAM = json.loads((ROOT / "UPSTREAM.json").read_text(encoding="utf-8"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def validate_sources():
    for name in SOURCE_FILES:
        if not (ROOT / name).is_file():
            raise ValueError("Missing preferred source/notice: " + name)
    if sha((ROOT / "LICENSES/MPL-2.0.txt").read_bytes()) != UPSTREAM["license_sha256"]:
        raise ValueError("Full verified MPL license text is missing/changed")
    scope = read_json(ROOT / "FILE-LICENSES.json")
    if scope["covered_license"] != "MPL-2.0" or set(scope["covered_source_files"]) != {
            "src/game/" + GOLD, "src/game/" + VILLAGE, "src/client/" + LANG}:
        raise ValueError("Covered source license scope changed")
    if set(scope["game_archive_covered_files"]) != {GOLD, VILLAGE} or scope["client_archive_covered_files"] != [LANG]:
        raise ValueError("Covered pack paths changed")
    if scope["independent_local_license"] != "MIT":
        raise ValueError("Unexpected local license scope")
    if read_json(ROOT / "src/game" / WATCH) != {"neoforge:conditions": [{"type": "neoforge:false"}]}:
        raise ValueError("Reviewed watch crafting restriction changed")
    if read_json(ROOT / "src/game" / EEL_TAG) != {"replace": True, "values": []}:
        raise ValueError("Reviewed Eel block-food restriction changed")
    for name, banned in REMOVALS.items():
        table = read_json(ROOT / "src/game" / name)
        if table.get("type") != "minecraft:fishing" or len(table.get("pools", [])) != 1:
            raise ValueError("Unexpected bonus table shape")
        pool = table["pools"][0]
        entries = pool.get("entries", [])
        if pool.get("rolls") != 1 or pool.get("bonus_rolls", 0) != 0 or pool.get("conditions") or not entries:
            raise ValueError("Bonus fallback/roll policy changed")
        if any(e.get("type") != "minecraft:item" or e.get("conditions") or e.get("weight", 1) <= 0
               or e.get("name") in banned for e in entries):
            raise ValueError("Bonus table has an unsafe/blocked reward")
    notes = read_json(ROOT / "src/client" / LANG)
    if set(notes) != NOTE_KEYS or not all(isinstance(v, str) and v for v in notes.values()):
        raise ValueError("Only the two approved Eel override keys may ship")
    if read_json(ROOT / "src/game/pack.mcmeta")["pack"]["pack_format"] != 48:
        raise ValueError("Unexpected gameplay pack format")
    if read_json(ROOT / "src/client/pack.mcmeta")["pack"]["pack_format"] != 34:
        raise ValueError("Unexpected client pack format")


def verify_upstream(jar_path):
    if sha(jar_path.read_bytes()) != UPSTREAM["jar_sha256"]:
        raise ValueError("Tide source release changed; reassess the material/grant")
    with zipfile.ZipFile(jar_path) as archive:
        metadata = tomllib.loads(archive.read("META-INF/neoforge.mods.toml").decode())
        if metadata["license"] != "MPL-2.0":
            raise ValueError("Unexpected release license declaration")
        for name, expected in UPSTREAM["original_resource_sha256"].items():
            if sha(archive.read(name)) != expected:
                raise ValueError("Reviewed original resource changed: " + name)
        for name, banned in REMOVALS.items():
            expected = deepcopy(json.loads(archive.read(name)))
            entries = expected["pools"][0]["entries"]
            removed = [e for e in entries if e.get("name") in banned]
            if len(removed) != len(banned) or {e["name"] for e in removed} != banned:
                raise ValueError("Reviewed reward inventory changed")
            expected["pools"][0]["entries"] = [e for e in entries if e.get("name") not in banned]
            if expected != read_json(ROOT / "src/game" / name):
                raise ValueError("Loot modifications exceed the reviewed changes")
        if json.loads(archive.read(EEL_TAG)) != {"values": ["minecraft:bedrock"]}:
            raise ValueError("Original Eel tag changed")
        if not NOTE_KEYS <= set(json.loads(archive.read(LANG))):
            raise ValueError("Reviewed translation keys changed")


def compare_installed(game_dir):
    gameplay = game_dir / "moonlight-global-datapacks/monocreate_tide_gates"
    notes_file = game_dir / "resourcepacks/monocreate_tide_notes" / LANG
    for name in GAME_FILES:
        if name != "pack.mcmeta" and (ROOT / "src/game" / name).read_bytes() != (gameplay / name).read_bytes():
            raise ValueError("Installed gameplay differs; preserve/review user changes: " + name)
    old = read_json(notes_file)
    current = read_json(ROOT / "src/client" / LANG)
    if not set(current) <= set(old) or any(current[k] != old[k] for k in current):
        raise ValueError("Reviewed Eel text differs from installed text; ask before replacing")
    return {"gameplay_data_files_identical": 4, "eel_strings_identical": 2,
            "omitted_local_override_keys": sorted(set(old) - set(current))}


def protected_snapshot(game_dir):
    paths = []
    for name in ("mods", "config", "defaultconfigs", "moonlight-global-datapacks", "resourcepacks"):
        paths.extend((game_dir / name).rglob("*"))
    paths.append(game_dir / "options.txt")
    return {p.relative_to(game_dir).as_posix(): sha(p.read_bytes()) for p in paths if p.is_file()}


def write_archive(target, paths):
    with zipfile.ZipFile(target, "x") as archive:
        for name, source in sorted(paths.items()):
            if name.startswith("/") or ".." in Path(name).parts:
                raise ValueError("Unsafe archive path")
            info = zipfile.ZipInfo(name, ZIP_DATE)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build(output=None):
    validate_sources()
    output = ROOT / "build" if output is None else Path(output)
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError('Output must be empty; existing files preserved')
    common = {n: ROOT / n for n in COMMON_FILES}
    plans = {
        GAME_NAME: {**common, **{n: ROOT / "src/game" / n for n in GAME_FILES}},
        CLIENT_NAME: {**common, **{n: ROOT / "src/client" / n for n in CLIENT_FILES}},
        SOURCE_NAME: {n: ROOT / n for n in SOURCE_FILES},
    }
    artifacts = []
    for filename, paths in plans.items():
        target = output / filename
        write_archive(target, paths)
        with zipfile.ZipFile(target) as archive:
            if len(archive.namelist()) != len(set(archive.namelist())) or set(archive.namelist()) != set(paths):
                raise ValueError("Archive violated its explicit file allowlist")
            for name, path in paths.items():
                if archive.read(name) != path.read_bytes():
                    raise ValueError("Archive/source mismatch")
        artifacts.append(target)
    report = {"date": datetime.now(timezone.utc).date().isoformat(), "version": VERSION,
              "artifacts": [{"file": p.name, "bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in artifacts],
              "preferred_source_paths": list(SOURCE_FILES), "mpl_covered_files": 3,
              "installed": False, "published": False, "options_changed": False,
              "worlds_opened_or_edited": False, "runtime_acceptance": "NOT TESTED"}
    (output / "manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return tuple(artifacts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-upstream", type=Path)
    parser.add_argument("--compare-installed-root", type=Path)
    args = parser.parse_args()
    before = protected_snapshot(args.compare_installed_root) if args.compare_installed_root else None
    if args.verify_upstream:
        verify_upstream(args.verify_upstream)
    comparison = compare_installed(args.compare_installed_root) if args.compare_installed_root else None
    artifacts = build(args.output)
    if before is not None:
        if protected_snapshot(args.compare_installed_root) != before:
            raise ValueError("Installed files/options changed during staging")
        print("Installed gameplay/Eel text comparison passed; installed files/options unchanged:", comparison)
    manifest_path = artifacts[0].parent / "manifest.json"
    report = read_json(manifest_path)
    report.update({"upstream_verified": args.verify_upstream is not None,
                   "installed_comparison": comparison,
                   "protected_files_unchanged": True if before is not None else "not requested"})
    manifest_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for path in artifacts:
        print(f"Staged {path.name}: SHA-256 {sha(path.read_bytes())}")


if __name__ == "__main__":
    main()
