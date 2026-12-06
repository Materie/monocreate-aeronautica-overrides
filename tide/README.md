# MonoCreate Aeronautica Tide Compat — staged candidate

Two separately installable pack types, plus matching preferred source. No live
installation, resource-pack selection or publication is performed by this project.

## Contents and licenses

- Gameplay pack: existing watch recipe-disable stub, empty Eel block-food tag and
  two modified bonus loot tables. Four gameplay resources are unchanged.
- Client pack: ONLY the two approved Eel journal/tooltip corrections. Seven old
  policy/roadmap overrides are omitted; installed Tide supplies those defaults.
- The copied/modified loot tables and language file remain MPL-2.0, including
  local changes within them. They are preferred editable JSON, not generated
  from copied prose embedded in Python. See FILE-LICENSES.json and NOTICE.txt.
- Separate independent packaging/test code, local stubs/metadata and local docs
  use MIT. That notice does not relicense the covered files or upstream mod.
- Full MPL text, credits, exact source/release evidence and source-availability
  notice are present in both pack archives and the source archive.

## Build from source (Python 3.11+, no original mod or network needed)

Unpack the matching source ZIP to an empty directory. Edit preferred JSON files
directly; record changes/version and update policy tests for a fork as needed.

```powershell
python -B build.py
python -B -m unittest discover -p test_tide_compat.py -v
```

From this instance root instead: `python -B tools/tide-compat/build.py`.
The outputs in the project's build/ directory are:

- `monocreate-aeronautica-tide-gates-1.0.0.zip` — server-data pack, format 48.
- `monocreate-aeronautica-tide-notes-1.0.0.zip` — client resource pack, format 34.
- `monocreate-aeronautica-tide-compat-1.0.0-source.zip` — preferred inputs, licenses and tools.

The builder packages only an explicit allowlist. Old files, original JARs, private
planning docs, options/backups and directory contents are not recursively copied.
Unmodified source reproduces all three ZIPs in the same Python/zlib environment.
No authorization/signing keys are needed to build changed source.

Optional maintainer checks, not source-build dependencies:

```powershell
python -B tools/tide-compat/build.py --verify-upstream minecraft/mods/tide-neoforge-1.21.1-2.1.1.jar --compare-installed-root minecraft
```

These read the reviewed original JAR and local installed data, validate exact
version/transforms/text, and check that installed files/options stay unchanged.
They never modify the original or contact a service. No install flag is offered.

## Migration is a separate approval

Read RELEASE-NOTES.md before any approved disposable test. Replace the OLD notes
pack/selection rather than layering this one above it: lower-pack overrides for
the omitted seven keys would otherwise remain visible. Do not replace options.txt
or erase unrelated pack choices. No UI selection is automated here.

Similarly replace only the old Tide gameplay extension in the approved test setup,
not the other progression packs. Source ZIP is not a gameplay/resource pack.
Nothing here restores special rewards, deactivates existing watches, modifies
advancement criteria or implements the future fishing danger-zone service.

For publication, present both packs with the matching source ZIP and the supplied
notices/rights. Maintainers/AI agents publishing on the owner's behalf must obtain
explicit approval for destination and exact files first. This workflow does not
restrict downstream license rights. No public repository/release has been created
by this project. Live client/server,
pack-priority, recipe/tag/loot and text-layout acceptance are still required.

## Canonical packaging

Canonical build stem: `monocreate-aeronautica-tide-compat-1.0.0`. Display/packaging only; runtime IDs,
namespaces, dependency pins, saved data and gameplay are preserved.
Output must be empty; both binary/data downloads and matching source
must retain all scoped licenses/notices. PACKAGING-PROVENANCE.json records
parent hashes. Historical export records describe parents, not current hashes.
Source-only build/test instructions above use external dependencies only.
No publication, installation or runtime acceptance is implied.
