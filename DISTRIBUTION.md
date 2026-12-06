# monocreate-aeronautica-overrides — distribution notes

Original Materie release documentation with AI assistance, 2026-12-02.

These distribution notes alone are MIT; see LICENSE-DISTRIBUTION.txt.

Not an official Minecraft product; not approved by or associated with Mojang or Microsoft.
This project does not imply endorsement by its installed dependencies.

## Downloads and source

Keep the following artifacts and matching source archives together in the same release.
The repository contains readable preferred source; each component README describes its build.
SHA256SUMS records the exact release assets. Dependency JARs are not included.

- `monocreate-aeronautica-artifacts-controls-1.0.0-source.zip`
- `monocreate-aeronautica-artifacts-controls-1.0.0.zip`
- `monocreate-aeronautica-create-food-compat-1.0.0-source.zip`
- `monocreate-aeronautica-create-food-compat-1.0.0.zip`
- `monocreate-aeronautica-recipe-raid-controls-1.0.0-source.zip`
- `monocreate-aeronautica-recipe-raid-controls-1.0.0.zip`
- `monocreate-aeronautica-tide-compat-1.0.0-source.zip`
- `monocreate-aeronautica-tide-gates-1.0.0.zip`
- `monocreate-aeronautica-tide-notes-1.0.0.zip`

Preserve all scoped licenses, notices and provenance. No repository-wide MIT
notice supersedes a component or upstream file's terms.

## Component layout and license scopes

Build each subdirectory separately; there is no combined runtime ZIP.
Recipe/raid and Artifacts retain their local and upstream scopes/notices.
Create Food includes GPL-covered modified material: provide its exact matching
source ZIP alongside its runtime ZIP, not merely a link to upstream.
Both Tide gates and client notes share the Tide compat source ZIP. Retain
MPL-2.0, FILE-LICENSES.json and NOTICE.txt with both downloads.

## Compatibility

Use the exact Minecraft/NeoForge/dependency versions described by the component
source. Packaging/build evidence does not certify every gameplay path or an
existing world's safe migration. Do not combine older same-ID helper JARs
with their replacements.
