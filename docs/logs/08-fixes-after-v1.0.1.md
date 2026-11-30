# Plan 12 - fixes after v1.0.1

## Backend
| Item | Done |
|---|---|
| No component photo download | removed the `image_finder` agent (profile + prompt), the web photo search, `download_image`, `_save_image`, `fetch_image`, the distributor photo URLs, the `GET /api/components/{id}/image` endpoint, `has_image` in the component card, and the config keys `indexer.image_max_px`, `indexer.image_search`, `paths.images_dir`. The `components.image_file` column stays (old databases keep working); old files in `data/images` are no longer used and can be deleted |
| Default server name and access key in config.json | only the app needs them: `app/assets/config.json` has `default_server_url` `127.0.0.1:8420` and `default_client_key` `12345`, public placeholders used only when the build has no `app/.env` (the `--dart-define` values win, then what is saved in Settings). `server/config.json` has none (a `client` section added first was removed after review): `ELE_CLIENT_KEY` comes only from `.env` / the environment, and a warning is logged at start if it is still the placeholder `12345` |

`merge_config.py` only adds keys, so an updated installation keeps the old image keys in its `config.json`;
nothing reads them.

## UI
| Item | Done |
|---|---|
| A colour per tag | `tagColor(name)`: a stable hash of the tag name picks from `theme.tag_palette` (14 colours, may repeat); replaces the per-kind `theme.tag_colors` |
| Filter bar | the drop-down is gone. The filter button shows a bar at the top of the document list: the tag kinds (Project, PCB) side by side, each with its own clear button (and the number selected) and a vertical list of its tags, one per line, scrollable above `browser.filter_list_height` (168 px); tap a tag to select it (filled, with a check mark). First built as one horizontal tag row per kind, changed after review. The search field moved from the app bar into the page, below the filter bar |
| Component index | the bar entry "Component viewer" is now "Component index" |
| Scroll hint on wide tables | `ScrollShadows` (`app/lib/widgets/scroll_shadows.dart`): a scroll view (horizontal or vertical) with an inner shadow on each side where content is hidden; used for the document table and the filter lists |
| Scrollable main page | the tool rows still share the height (3:2) while they fit; each row keeps at least `home_min_row_height_px` (150, a single-card row 1.3x) and the page scrolls |

## Checks
- server: 31 tests pass. The plan 9 photo test is replaced by one that indexes a part and checks that no photo
  agent is called, no `has_image` is returned and the image endpoint is gone.
- app: `flutter analyze` clean; 9 tests pass (new: `scroll_shadows_test.dart`, no shadow when the content fits,
  then the right, both, the left one while scrolling).
- web build against a test server (port 8431, test tags added), headless Chrome at 400 px:
  - filter bar with scrollable rows, edge shadows and clear buttons;
  - a selected PCB tag filters the list;
  - search below the bar;
  - the BOM table shows the right-hand shadow;
  - the home page scrolls in a 360 px high window;
  - dark mode.

## Icon: orbit arc
`versions/app_icon_v11.svg`: v04 plus an orbit arc like
`versions/example.png`, no stars. The arc is a crescent (tapered at both ends, 18 px at the widest) cut out of
the chip, part of a circle centred on the rocket axis that crosses it about a third of the way from the nose and
bulges towards the nose; a 14 px gap around the rocket makes the rocket sit in front of it. PNGs re-rendered
(`app_icon`, `app_icon_foreground`, `app_icon_256`) and the platform icons regenerated with
`dart run flutter_launcher_icons`.

After review, `versions/app_icon_v12.svg` (now `app_icon.svg` and `app_icon_foreground.svg`):
- the arc is off-centre: its circle's centre is beside the rocket axis, so it runs nearly level on the left,
  crosses the upper part of the rocket at a slant and curves down on the right, like the example. Its ends are
  where it would leave the chip (inset 48 px);
- the rocket is one outline whose fins end in separate points, with a notch on each side of a short nozzle
  (`/|\` instead of `/\`).

## Icon v13: bigger chip, small-size design
- `versions/app_icon_v13.svg` (= `app_icon.svg`): v12 with the chip, pins, rocket and arc 1.2x bigger. The
  Android adaptive foreground (`app_icon_foreground.svg`) uses 1.1x: Android insets it by 16 % and a circular
  launcher mask would cut off the outer pins at 1.2x.
- `versions/app_icon_v13_small.svg` (= `app_icon_small.svg`): the inverted design for small sizes. The icon has
  the shape of the main icon's chip, scaled so that the pins reach the icon edges, with a transparent background
  (not a rounded square): a dark blue body with the same corner ratio, pins and a white rocket and orbit arc (thicker; a dark gap around the rocket).
  After review: no glow, white pins, and the chip at the full icon size (the pins reach the edges). iOS icons
  may not be transparent, so there the small design sits on `#10121F`.
- `app/tool/icons.py` applies them by size:
  1. renders the SVGs (headless Chrome) and makes `app_icon_256.png`;
  2. runs `flutter_launcher_icons`;
  3. replaces every generated icon of at most 64 px with the small design: Android mdpi 48, iOS 20-60 (no
     alpha, on `#10121F`), macOS 16/32/64, the web favicon;
  4. rebuilds `windows/runner/resources/app_icon.ico`. It had only 256 px; it now has 16, 20, 24, 32, 40, 48 and
     64 px from the small design, plus 128 and 256 px from the full one.

  The adaptive layers keep the full design.

## Purchase lists: project tag, sort by document date
- Purchase lists can carry project tags (`tag_kinds` project, pcb, purchase): they appear in the upload and edit
  pages, on the cards and in the filter panel (generic, from the document type).
- Sort "Document date" (for types with a `document_date` field, i.e. purchase lists). The dates are kept as written
  on the invoice, so the server parses them (`parse_date`: `2026-11-17`, `17.11.2026` / `17-11-26` / `17/11/2026`,
  `27-MAR-26`, `27 March 2026`) and sorts in Python; documents without a readable date come last in both orders.
- Checks: `tests/test_plan12.py` (date formats, both orders, project filter on purchase lists); web build at 400 px:
  the filter panel, a purchase list with a project tag, and the sort in both orders.
