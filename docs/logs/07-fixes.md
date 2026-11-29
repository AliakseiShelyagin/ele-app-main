# 07 — Plan 10: fixes

Date: 2026-11-29

## Icon
| Item | Done |
|---|---|
| Simpler, more of the icon space | rocket + chip only, the motif spans ~83 % of the icon height (was ~65 %) |
| One shade, close to white | white + `#D3D8E8` (fins, flame); the old second grey `#A9B0C8` is gone |
| Rocket thin, vertical, no windows | a slim vertical body (192 × 670 px of 1024) without a window |
| Chip like the component index icon | outlined rounded square with two legs per side, the same as `comp_ic.svg` / `chip.svg`; legs centred exactly on each side |
| Chip over the rocket | the rocket is cut out around the chip with a mask, so the gap shows the background instead of a tinted square |
| Background gradient | `#1A1E36` (top left) → `#10121F` (bottom right), barely visible |
| Android adaptive icon | the background is now an image with the same gradient (`app_icon_background.svg/png`). The foreground was drawn at 60 % *and* inset another 16 % by `flutter_launcher_icons`, which made the plan-9 launcher icon small; it is now drawn at 90 % and fills the safe zone |

Files: `app/assets/icon/app_icon.svg`, `app_icon_foreground.svg`, `app_icon_background.svg` (+ rendered PNGs,
`app_icon_256.png` for the Linux window), regenerated with `dart run flutter_launcher_icons`.

### Icon, second round (after review)
Ten variants were drawn (`app/assets/icon/versions/`), three kept after review (v04, v07, v10) and redrawn with a
thinner, less curved rocket (flat base, small swept fins, no trail, no windows) and a neutral grey shade `#D4D4D4`.
**v04** (a white chip with the rocket cut out of it at 45°) is the app icon now: `app_icon.svg` is a copy of it,
`app_icon_foreground.svg` the same without the background; the platform icons were regenerated.

## UI
| Item | Done |
|---|---|
| BOM icon letters overlap | frame widened to 21 units, letters B / O / M spaced evenly (≈1.5 units clear between them, equal margins) |
| Barcode icon bars | four bars at an even 3-unit pitch, centred in the frame (were 2.5 / 2.5 / 3) |
| Scanner: exact match in the index | the window opens fully and the camera stops (as before) |
| Scanner: no exact match / not in index | the window slides up only partly (`sheet_peek_fraction`) and the camera keeps scanning; maximizing the window (≥ `scanner.sheet_max_fraction` 0.97, drag or tap on the handle) pauses the scanning, dragging it down again resumes it |
| Scanner: another component while partly open | it is added and the window shows the list "Found by the scan" (preview / in index / similar badges, "+" for previews); a card opens its details with a back arrow to the list |

How the collecting works (`scanner_page.dart`, `scan_logic.dart`):
- everything found is one list of `Found` entries (index component, live-lookup preview, or only a card for
  similar / ambiguous hits whose details load when opened). `mergeFound` adds only new components: the same
  index id or the same part number (a preview that was added to the index meanwhile is still the same).
- the codes a result was shown for leave the scan queue and are remembered for this window (`_seen`), so the label
  that stays in view is not searched or looked up again (the live lookup calls the part_detector agent).
  A label that gave nothing is remembered too. Closing the window forgets them.
- on PC (wide layout) nothing changed: a result stops the camera, the result is on the right.

Verified in headless Chrome at phone width with a fake camera (a y4m video: 15 s a label not in the index, then
15 s an indexed one) against a test server without agent keys:
- the preview opened partly while the highlights kept coming (scanning went on);
- the indexed label then turned the window into the list of both;
- the looped video added nothing twice;
- tapping the handle maximized the window and the decode requests stopped at that moment;
- a video with only the indexed label opened the component fully and stopped the camera.
Unit tests: `ScanQueue.removeAll`, `mergeFound` / `Found.sameAs`. On a real phone this is still to be tried.

## Releases
| Item | Done |
|---|---|
| `release/` as a git submodule | own repository (branch `main`, origin `../ele-app-release.git` = `https://github.com/AliakseiShelyagin/ele-app-release.git`), added with `git submodule add`; the `release/` line is gone from the root `.gitignore`. The GitHub repository does not exist yet: create `ele-app-release` (empty), then `git -C release push -u origin main --follow-tags` |
| `--release [platforms]` / `--version` | `app/build.sh --release apk,windows,linux --version 1.2.0`; without `--version` the minor version goes up by one (0.0.2 → 0.1.0), the build number always +1. Default platforms: apk + the host's desktop, on Windows also linux when WSL has Flutter. Builds into `release/`, then `git commit -m v<version>` + tag `v<version>` there. A failed build restores the old pubspec version and commits nothing; an existing tag stops the release |
| PowerShell | `build.ps1 --release …` runs `build.sh` with the bash of Git for Windows (one implementation of the release logic); `build.ps1` reads `$args` now, so `run -d chrome` no longer loses `-d` (it was taken as `-Debug`) |
| Linux from Windows | `app/tool/build_linux_wsl.sh` (was a scratch script in plan 9): rsync to `~/ele-build/app` in WSL, build there, archive straight into the release folder |
| `*.sh` line endings | `app/.gitattributes`: `*.sh text eol=lf` (WSL runs them) |

Notes:
- the APK is ~57 MB: GitHub warns above 50 MB per file and refuses above 100 MB. Every release adds ~80 MB to
  the repository history. Git LFS (installed, 3.0.1) or GitHub Releases would keep the repository small;
  nothing like that is set up.
- the release commit is only in `release/`; `app/pubspec.yaml` (new version) and the submodule pointer in the
  main repo are left for you to commit.

### Releases, changed after review
`release/` is no longer a repository: the main repo (public) holds the releases. `release/` is in `.gitignore`
again, its `.git` was removed (the builds stay), and the submodule entry is gone from `.gitmodules`.
`build.sh --release` now:
1. refuses when `app/` has uncommitted changes other than `pubspec.yaml` (`--allow-dirty` to build anyway);
2. bumps the version and builds into `release/` (a failed build restores the version, nothing is committed);
3. commits `pubspec.yaml` in `app/` as `v<version>`, then commits only the `app` pointer in the main repo as
   `v<version>` (other changes there are not included) and adds the annotated tag `v<version>`.
Tested in a throwaway main repo + app submodule with a fake flutter: dirty refusal, failed build, minor bump
(1.0.0+4 -> 1.1.0+5), `--version 2.0.0`, and an existing tag.

