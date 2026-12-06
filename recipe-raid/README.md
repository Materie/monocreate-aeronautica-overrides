# MonoCreate Aeronautica Recipe and Raid Controls — staged candidate

Minecraft 1.21.1 / NeoForge 21.1.265, server-data pack format 48.
Read RELEASE-NOTES.md and REQUIRED-SETTINGS.json; settings are key-only operator
instructions, not files to copy over user configs. Apply only in a separately
approved test/deployment scope, retaining unrelated settings and comments.
Existing effective per-world serverconfig and client synchronization need review;
defaultconfigs only seed new worlds. No config or world is accessed by this build.

## Portable build

Python 3.11+, standard library only. From this source directory:

```powershell
python -B build.py
python -B -m unittest discover -p test_candidate.py -v
```

Outputs: build/monocreate-aeronautica-recipe-raid-controls-1.0.0.zip and its -source.zip.
EXPORT.json is the exact source/hash and pack mapping. Editable src/ files are
preferred source. No mod JARs, launcher, private fixtures or network are needed.
After intentionally changing inputs/version, update the reviewed hashes.
Fixed ZIP metadata yields byte-identical builds in the same Python/zlib environment.
Recipe gates do not confiscate items or establish that every acquisition is blocked.
Live integrated/dedicated, reload, pack-priority and recipe/raid tests remain pending.

## Canonical packaging

Canonical build stem: `monocreate-aeronautica-recipe-raid-controls-1.0.0`. Display/packaging only; runtime IDs,
namespaces, dependency pins, saved data and gameplay are preserved.
Output must be empty; both binary/data downloads and matching source
must retain all scoped licenses/notices. PACKAGING-PROVENANCE.json records
parent hashes. Historical export records describe parents, not current hashes.
Source-only build/test instructions above use external dependencies only.
No publication, installation or runtime acceptance is implied.
