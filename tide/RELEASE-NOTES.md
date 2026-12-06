# MonoCreate Aeronautica Tide Compat — staged candidate

For the reviewed Tide 2.1.1 on Minecraft 1.21.1. Gameplay pack format 48;
client resource-pack format 34. Not installed, enabled, live-tested or published.

Gameplay remains the same as the installed Tide extension:
- Block Enchanted Pocket Watch crafting, not existing item use or possession.
- Empty the Chasm Eel block-food tag, preserving eel acquisition.
- Midas bonus: no totems or enchanted golden apples; normal retained rewards stay.
- Hero bonus: no totems; all other retained rewards stay.
No new reward, danger-zone enforcement, advancement criterion or configuration
change is introduced. No inventory or existing-watch confiscation.

English notes now override only the approved Eel journal/tooltip corrections.
The Coelacanth/Midas Fish descriptions, watch/rod tooltips and freezing challenge
texts fall back to installed Tide. No default prose is copied into extra overrides.
Future rod wording is not included because that reward integration is not active.

IMPORTANT: the old nine-entry notes pack must be disabled/replaced, not left
enabled underneath this two-entry pack. Missing keys fall through to lower packs;
layering the new pack over the old one would leave seven old annotations visible.
Do not overwrite players' entire options.txt or resource-pack selections. No
automatic selection, replacement, installation or cleanup is provided.

On an approved DISPOSABLE setup, replace only the old Tide gameplay/notes packs
with the corresponding new packs and preserve unrelated progression controls.
Do not replace the whole temporary-gates pack, enable duplicate copies, or install
the source ZIP as a pack. Preserve configs, other packs and player data.

Required live checks: pack discovery/priority; watch recipe actually absent;
eel cannot consume bedrock; real rod bonus results always retain valid ordinary
loot; normal fishing/crates/enchanting unchanged; English journal/tooltips/layout
correct; seven defaults restored with old notes disabled; restart/reload and
dedicated/integrated behavior. No such live checks are claimed by this build.

Licenses, attribution and preferred-source availability are in NOTICE.txt,
FILE-LICENSES.json and LICENSES/. Maintainer/AI publication on the owner's behalf
requires separate approval of destination and exact contents. This workflow is
not an extra license condition or restriction on downstream license rights.
