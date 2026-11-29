# 04 — Plan 7: fixes after the first execution

Date: 2026-11-29

## UI
| Item | Done |
|---|---|
| Shadows / separation | cards elevation 3 with a stronger shadow; page background off-white `#F6F7F4` (dark `#141414`) with white / `#212121` cards; app bar and info bar cast shadows |
| Notifications over the bottom bar | the info bar is now the Scaffold's `bottomNavigationBar` (or top bar), so floating snack bars appear above it |
| Bar on top for PC | on top whenever the window is wide (≥ 900 px) or in the desktop app; bottom on phones |
| BOM icon | rounded frame with the letters "BOM" |
| Green | more saturated, closer to yellow: light primary `#56A81F`, dark `#9BD45A` (vibrant palette, seed `#6DB52A`); selection colours toned down |
| Scanner on PC | buttons 200×56 px, larger icons and text; the search toggle is a green circle |
| Tags | colour per kind (project teal, PCB blue, version amber, purchase ID purple), fully rounded |
| Enter in tag picker | exact match → select, otherwise first match (highlighted) → select, no match → create |
| Tag editor | one card per kind, the same panel as the picker: search, "New tag" first, one tag per line, rename button; delete cross in super-user mode |
| Filter | dropdown menu (checkbox items, stays open while toggling, "Clear filter") |
| Manual component addition | "+" in the component index → part number (required), manufacturer, package, description → indexed in the background |
| BOM viewer date | own line, calendar icon, bold value |
| Purchase viewer dates | document / order / delivery / upload date on one prominent line |
| Person names | `PersonChip`: saturated colour from a stable hash of the name (same name → same colour), on its own line. Used for the creator and the contact |
| JSON editor | syntax highlighting (keys, strings, numbers, literals, punctuation) and a "Save" button with a floppy icon |
| Download original | button in both viewers and on every list row. It downloads with the auth header and saves through a save dialog (a browser download on web) |
| Lists instead of cards | document browsers are now row lists ("Add …" first, download button on the right) |

## Backend
- **Auto version per PCB:** BOMs sharing a PCB tag form one history ("family"). Without PCB tags, the same name groups them.
  An upload with no version gets the next one: the highest existing version (natural sort) with its last number
  incremented (v1.0 → v1.1, v1.9 → v1.10, v2 → v3). The first BOM of a PCB gets `documents.default_bom_version`.
  *This changes the earlier grouping by name*: two files with different names but the same PCB tag are now versions of one BOM.
- **Agents:** prompts are in `config.json → agents.prompts` (`$types` / `$keys` placeholders). Token limits went up
  (classifier 600, summarizer 4000) and so did the input sizes (`agents.input_limits`). The summarizer may decode
  manufacturer part-number schemes and use well-known facts about the exact part, but it is still told to write
  "Unknown" rather than guess.
- **Icons without API search:** every component gets a type icon (`components.icon`, mapping in
  `config.json → indexer.type_icons`). The app draws `assets/icons/comp_<icon>.svg`: resistor, capacitor, inductor,
  ferrite, diode, LED, transistor, crystal, connector, switch, fuse, antenna, sensor, IC, unknown. A photo is still
  preferred when a source provides one.
- **Super-user password hash:** the server stores only `ELE_SUPERUSER_PASSWORD_HASH` (sha256 hex). The client hashes the
  password and sends `HMAC-SHA256(hash, nonce:client_id)` for a fresh nonce, so the hash cannot be replayed.
  The old `ELE_SUPERUSER_PASSWORD` is still accepted as a fallback, with a deprecation warning in the log.
- **Distributor APIs** are switched off in `config.json` (plan note: not used for now).
- **DB migration:** `components.icon` and `components.user_data` are added automatically to existing databases.
- **Deployment:** `install.sh` now merges keys that are new in the repo's `config.json` into an installed one
  (`deploy/merge_config.py`). Existing values are kept, so an old installation keeps its old agent `max_tokens`
  until they are changed by hand or by the super user.

## Verification
- Server: 23 pytest tests pass. New tests cover auto-versioning, manual add + icons, prompts from config,
  hash login (including rejection of a bare hash), and the original-file download.
- App: `flutter analyze` is clean, the tests pass, and the web release build succeeds.
- Headless Chrome against the real server (a migrated old database): home in light + dark, PC + mobile, BOM list,
  filter dropdown, BOM view, purchase list + viewer, tag editor, PC scanner, component index with type icons,
  the add-component dialog, super-user login with the hash, the JSON editor.
- Not checked visually: Enter in the tag picker, the save dialog of a real download, snack bar placement.
