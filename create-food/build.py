"""SPDX-License-Identifier: GPL-3.0-only

Build the separately identified GPLv3 data pack and a matching editable source
archive. No Minecraft, JDK, upstream download or upstream JAR is needed to build.
See NOTICE.txt and COPYING. No warranty. Never installs or accesses a world.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = "1.0.0"
NAME = f"monocreate-aeronautica-create-food-compat-{VERSION}"
UPSTREAM = json.loads((ROOT / "UPSTREAM.json").read_text(encoding="utf-8"))
RECIPE = UPSTREAM["recipe_path"]
PACK_FILES = ("pack.mcmeta", "COPYING", "NOTICE.txt", "PACKAGING-PROVENANCE.json", RECIPE)
SOURCE_FILES = (*PACK_FILES, "UPSTREAM.json", "build.py", "test_pack.py", "README.md")
ZIP_DATE = (2026, 11, 22, 0, 0, 0)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_archive(target, files):
    """Explicit paths only, with stable metadata. Never recursively include build output."""
    with zipfile.ZipFile(target, "x") as archive:
        for relative in sorted(files):
            if Path(relative).is_absolute() or ".." in Path(relative).parts:
                raise ValueError("Unsafe archive path")
            info = zipfile.ZipInfo(relative, ZIP_DATE)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (ROOT / relative).read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify_upstream(jar):
    """Optional maintainer check, NOT a required input for rebuilding editable source."""
    if sha(jar.read_bytes()) != UPSTREAM["jar_sha256"]:
        raise ValueError("Create Food release changed; review required")
    with zipfile.ZipFile(jar) as archive:
        original = archive.read(RECIPE)
        license_text = archive.read(UPSTREAM["license_path"])
        if sha(original) != UPSTREAM["recipe_sha256"] or sha(license_text) != UPSTREAM["license_sha256"]:
            raise ValueError("Upstream recipe/license evidence changed")
        if license_text != (ROOT / "COPYING").read_bytes().removesuffix(b"\n"):
            raise ValueError("COPYING must retain the upstream license text")
        expected = deepcopy(json.loads(original))
        if expected["ingredients"][1] != [{"tag": "c:cane_syrup_bottle"}, {"item": "hearthandharvest:syrup_bottle"}]:
            raise ValueError("Unexpected upstream ingredient")
        expected["ingredients"][1] = {"tag": "c:cane_syrup_bottle"}
        if expected != json.loads((ROOT / RECIPE).read_bytes()):
            raise ValueError("Changes exceed the reviewed recipe fix")
        values = json.loads(archive.read("data/c/tags/item/cane_syrup_bottle.json"))["values"]
        if values != [{"id": item, "required": False} for item in (
                "createfood:cane_syrup_bottle", "rusticdelight:syrup", "hearthandharvest:syrup_bottle")]:
            raise ValueError("Reviewed optional syrup tag changed")


def build(output=None):
    output = ROOT / "build" if output is None else Path(output)
    for relative in SOURCE_FILES:
        if not (ROOT / relative).is_file():
            raise ValueError(f"Missing preferred source or notice: {relative}")
    if sha((ROOT / "COPYING").read_bytes()) != UPSTREAM["local_copying_sha256"]:
        raise ValueError("Full GPL license text missing or changed")
    json.loads((ROOT / RECIPE).read_bytes())
    json.loads((ROOT / "pack.mcmeta").read_bytes())
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError('Output must be empty; existing files preserved')
    pack, source = output / (NAME + ".zip"), output / (NAME + "-source.zip")
    write_archive(pack, PACK_FILES)
    write_archive(source, SOURCE_FILES)
    return pack, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-upstream", type=Path)
    args = parser.parse_args()
    if args.verify_upstream:
        verify_upstream(args.verify_upstream)
    for path in build(args.output):
        print(f"Staged {path.name}: SHA-256 {sha(path.read_bytes())}")


if __name__ == "__main__":
    main()
