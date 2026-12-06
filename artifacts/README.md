# MonoCreate Aeronautica Artifacts Controls — staged candidate

Minecraft 1.21.1 / NeoForge 21.1.265 / Artifacts 13.2.5, pack format 48.
Combines the reviewed temporary acquisition controls and permanent food controls
without changing resource bytes. Read NOTICE.txt, RELEASE-NOTES.md and both policy
files. Required settings are an authored key-only checklist, NOT a config to copy.
Keep all 33 generateAsLoot=false values AND all five permanent food settings (two
overlap). Preserve unrelated values/comments; verify effective server settings,
client sync and restart behavior in a separately approved disposable test.

## Portable build

Python 3.11+, standard library only, no original JAR or network:

```powershell
python -B build.py
python -B -m unittest discover -p test_candidate.py -v
```

Outputs: build/monocreate-aeronautica-artifacts-controls-1.0.0.zip and its -source.zip.
Preferred editable JSON is in src/. EXPORT.json records the exact source hashes
and pack mapping; after intentional modifications/versioning review and update it.
Fixed ZIP metadata reproduces archives in the same Python/zlib environment.
Fourteen derived JSON tables retain upstream MIT; local MIT does not supersede
the supplied upstream notice. TABLE-CHANGES.json records exact upstream/output
hashes and the reviewed transformations, not upstream originals.
No gameplay assets/libraries or private fixtures are needed to build.
No live tests have been run; acquisition/eating/cooking/loot/reload and both
integrated/dedicated behavior still require separate acceptance.

## Canonical packaging

Canonical build stem: `monocreate-aeronautica-artifacts-controls-1.0.0`. Display/packaging only; runtime IDs,
namespaces, dependency pins, saved data and gameplay are preserved.
Output must be empty; both binary/data downloads and matching source
must retain all scoped licenses/notices. PACKAGING-PROVENANCE.json records
parent hashes. Historical export records describe parents, not current hashes.
Source-only build/test instructions above use external dependencies only.
No publication, installation or runtime acceptance is implied.
