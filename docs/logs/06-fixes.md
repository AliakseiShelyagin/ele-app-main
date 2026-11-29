# 06 — Plan 9: fixes

Date: 2026-11-29

## UI
| Item | Done |
|---|---|
| Overlap with the phone's navigation bar | Android draws edge to edge; `MaterialApp.builder` wraps every page in a bottom/side `SafeArea`, and the strip behind the system bar gets the bar colour |
| Sliding window animation | the scanner's result sheet slides up from the bottom edge (`scanner.sheet_slide_ms` 240, ease-out) |
| "Code detected" feedback | `/api/scanner/decode` returns each code's corner points (normalised, mapped back through the crop / upscale / 90° steps). The camera view highlights the code areas (white fill, green outline, fading out over `scanner.highlight_ms`) and flashes a white gradient glow around the frame when a new code was read (`scanner.glow_ms`) |
| Tags in the component index | "Assigned tags" (project, PCB) in the component window: `component_tags` table, `PUT /api/components/{id}/tags`; the index search also matches assigned tags; tag usage counts include them |
| App icon | `app/assets/icon/app_icon.svg`: white/grey rocket with an IC overlapping its tail on `#10121f`. It is rendered to PNG, and `flutter_launcher_icons` makes the Android (incl. adaptive), iOS, web, Windows and macOS icons. On Linux the GTK window icon is loaded from the bundled `assets/icon/app_icon_256.png` |
| "ELE" in the app name | "ELE toolkit": title, Android label, Windows window and file info, Linux window, web title and manifest, iOS display name (macOS bundle name left as `ele_app`) |

## Server
- **Photo during indexing:** when no distributor API delivered a photo and the part was identified, the
  `image_finder` agent (OpenRouter web search plugin via the new per-profile `extra` request options) returns direct
  image URLs. Each one is downloaded and checked; the first real image ≥ 60 px is stored (≤ 200 px).
  - Config: `indexer.image_search` (`enabled`, `max_candidates`, `min_side_px`), prompt `agents.prompts.image_finder`.
  - Cost: OpenRouter's web search is charged per search, a few cents per part.
  - Scanner previews skip the search; it runs in the background once a preview is added to the index.
  - Components that were indexed earlier get a photo with "Re-index".

## Build
- `build.sh` / `build.ps1` copy every release build into `../release`:
  - names: `ele-app-v<version>.apk`, `-windows-x64.zip`, `-linux-x64.tar.gz`, `-web.zip`;
  - `RELEASE_DIR` overrides the folder;
  - `./build.sh release` builds every target this host can build.
- `pubspec.yaml` version 0.0.2+2 (the hand-made `ele-app-v0.0.1.apk` stays). `build.sh` strips CR from `.env`
  values (Windows line endings).
- `release/` is ignored in the main repo (binaries).
- Linux in WSL (Ubuntu 26.04): `clang libgtk-3-dev liblzma-dev unzip mesa-utils` installed as WSL root,
  Flutter 3.50.1 in `~/flutter`. The app is copied to `~/ele-build/app` first, because building in the Windows folder
  would rewrite `.dart_tool` with Linux paths.

## Results
- `release/ele-app-v0.0.2.apk` (57.5 MB), `release/ele-app-v0.0.2-windows-x64.zip` (13.1 MB),
  `release/ele-app-v0.0.2-linux-x64.tar.gz` (10.6 MB), all with `app/.env` compiled in.
- The first Windows build failed: the generated `windows/flutter/ephemeral` was incomplete. Deleting it fixed it.
- Server: 31 pytest tests (new `test_plan9.py`: component tags, photo search with a fake agent and download, code
  positions). App: analyze clean, tests pass. The code positions were checked on a generated label, upright and rotated.
- Headless Chrome: assigning a project tag in the component index (Enter creates it), the tag shown in the scanner
  sheet at phone width.
- Not checked: the phone navigation bar inset, the camera highlight and glow, and the sheet animation on a real
  phone; the photo search against OpenRouter (needs the token); the Linux app on a Linux desktop.
