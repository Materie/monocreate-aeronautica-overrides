"""Locally authored 2026-11-24; MIT (see LICENSE).

Package explicit editable inputs only. No dependency downloads, installation,
world/config access or network operations. Hashes describe the reviewed candidate;
forks may deliberately update EXPORT.json after reviewing their changes.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe(name):
    path = PurePosixPath(name)
    if not name or "\\" in name or ":" in name or path.is_absolute() or ".." in path.parts or path.as_posix() != name:
        raise ValueError("Unsafe archive path: " + name)
    return name


def inputs():
    plan = json.loads((ROOT / "EXPORT.json").read_bytes())
    files = {}
    for name, expected in plan["source_sha256"].items():
        path = ROOT / safe(name)
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing input or disallowed symlink: " + name)
        data = path.read_bytes()
        if sha(data) != expected:
            raise ValueError("Reviewed input changed: " + name)
        files[name] = data
    for target, source in plan["pack_files"].items():
        safe(target)
        if source not in files:
            raise ValueError("Pack input absent from source allowlist: " + source)
    return plan, files


def archive(target, files):
    with zipfile.ZipFile(target, "x") as output:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(safe(name), (2026, 11, 24, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            output.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build(output=None):
    plan, files = inputs()
    output = ROOT / "build" if output is None else Path(output)
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError('Output must be empty; existing files preserved')
    name = safe(plan["artifact_stem"])
    pack, source = output / (name + ".zip"), output / (name + "-source.zip")
    archive(pack, {target: files[src] for target, src in plan["pack_files"].items()})
    archive(source, {**files, "EXPORT.json": (ROOT / "EXPORT.json").read_bytes()})
    return pack, source


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    for result in build(parser.parse_args().output):
        print(result.name + " SHA-256 " + sha(result.read_bytes()) + " (staged only)")
