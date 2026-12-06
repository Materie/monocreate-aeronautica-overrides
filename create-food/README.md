# MonoCreate Aeronautica Create Food Compat — staged candidate

An independently packaged, unofficial data-only fix for Create: Food **3.0.0**,
Minecraft **1.21.1**, NeoForge **21.1.265**, tested against the installed Create
**6.0.10** and Rustic Delight **1.7.1** dependency set. Live gameplay testing is
still pending. This is not a general-purpose patch for other releases.

## Editable source and license

The file under `data/` is the actual preferred editable recipe, not generated
object code. `build.py` only packages explicit files. The whole modified datapack
and its local tooling are offered under GPLv3; see `COPYING` and `NOTICE.txt`.
Upstream author credit, changes/date and exact provenance are preserved there
and in `UPSTREAM.json`. No upstream mod JAR or implementation code is bundled.

The fix retains the sweet-dough input, heated basin requirement, eight-cookie
yield and original mod/config conditions. It replaces the direct optional item
alternative with the existing optional syrup tag. It does not edit that tag or
enable cookies disabled by Create: Food's configuration.

## Build (no Minecraft or upstream JAR required)

Unpack the matching source archive into an empty directory, edit the JSON if
desired, and run Python 3.11+:

```powershell
python -B build.py
python -B -m unittest discover -p test_pack.py -v
```

Outputs in `build/`: `monocreate-aeronautica-create-food-compat-1.0.0.zip` and the matching
`monocreate-aeronautica-create-food-compat-1.0.0-source.zip`. ZIP metadata is fixed; rebuilding
unmodified source with the same Python/zlib environment reproduces the datapack.
No network, JDK, access key or instance directory is required. `--output` selects
a staging directory. `--verify-upstream <path-to-original-3.0.0.jar>` is an optional
maintainer check of the reviewed transformation and license, not a build dependency.
If modifying further, record your changes/date and update the release version.

## Installation and modification

No installation is performed by the builder. For a disposable test world, put
the DATAPACK ZIP (not the source ZIP) in that world's `datapacks/` folder, then
load/reload the world. Ensure the pack is enabled and above the original mod's
data using `/datapack list enabled`. Check logs and actually process cookies in
a heated basin with each intended syrup. Test dedicated server and singleplayer.

A pack-level global datapack loader can supply it instead, after separately
verifying that loader's folder and ordering rules. Do not install two copies or
leave the old combined compatibility helper active alongside a replacement.
Do not edit the original Create: Food JAR. No modpack/server deployment has been
authorized by this staged build. Test on copies, never the active world first.

To uninstall, remove this ZIP from the test world's datapacks while stopped and
restart; the original broken recipe behavior returns. Previously crafted items
are not removed. To use a modified version, build the edited source and replace
the test datapack ZIP; no signing or authorization keys are required.

## Publication checklist

Publish the matching source ZIP alongside each datapack release with equivalent
no-charge access and clear links. Keep it available as required; a link to the
upstream repository alone does not supply your modified source/tooling. The
datapack itself also contains the complete editable JSON and license/notice.
This packaging decision does not automatically determine copyleft scope for
unrelated independent mods. It does not grant permission for other mods' assets.

This remains an uninstalled stage pending gameplay tests and final release review.

## Canonical packaging

Canonical build stem: `monocreate-aeronautica-create-food-compat-1.0.0`. Display/packaging only; runtime IDs,
namespaces, dependency pins, saved data and gameplay are preserved.
Output must be empty; both binary/data downloads and matching source
must retain all scoped licenses/notices. PACKAGING-PROVENANCE.json records
parent hashes. Historical export records describe parents, not current hashes.
Source-only build/test instructions above use external dependencies only.
No publication, installation or runtime acceptance is implied.
