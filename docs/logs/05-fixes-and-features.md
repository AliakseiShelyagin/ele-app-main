# 05 — Plan 8: fixes and features

Date: 2026-11-29

## UI
| Item | Done |
|---|---|
| Side bar (wide layout) | on PC / desktop app / wide windows the info bar is a vertical bar on the left (240 px, `side_bar_width_px`): "icon Name" lines on top in a larger font, server status at the bottom with a 14 px dot. Phones keep the bottom bar |
| BOM icon | letters centred in the frame (B 5.8–9.1, O at 12, M 14.9–18.2), stroke 1.3 (frame 1.5) |
| Component link | the first column (part number) is the link to the component index; the separate "Component" column is gone |
| Price currency | the column is called "Price (PLN)" when the document has a currency |
| PCB tag single choice for BOMs | `DocumentType.single_tags = ("pcb",)`; the tag field shows "Change" instead of "Add"; the server keeps only the first PCB tag |
| Highlight from a component | opened from a component (scanner / index), the BOM or purchase list shows that component's rows first and highlighted (view only) |
| Version | shown only when a BOM has more than one version, as a neutral outlined block (`VersionBlock`), in the list and in the viewer |

## Parametric search
- Button with a tree icon (`param_tree.svg`) next to the search field of the component index.
- "Type" card (coloured header, single choice), then one card per parameter: header with a text field for a typed value,
  and a multiple-choice list with counts. Parameters without values are hidden unless in use.
- `POST /api/components/parametric {type, selected, text, items}` (`server/app/components/parametric.py`): faceted
  search over `components.params`. Every list contains only values that exist with the *other* filters applied. A filter
  is the union of the ticked values and the typed text (substring; spaces, case, µ/u, Ω/ohm, ± ignored). Values are
  sorted numerically with SI prefixes and fractions (1/8W).
- A ticked value that no longer exists with the other choices is shown crossed out in red. The search button is then
  greyed out, as it is when the typed text matches nothing. With 0 results the button says "Not found".
- The wide search button at the bottom opens the result list (`ComponentListPage`).

## Live component lookup for the scanner
- When a scan finds nothing in the index (no exact match and no hit ≥ `scanner.found_min_score` 90), the scanned codes
  go to `POST /api/components/lookup` (`server/app/components/live.py`):
  1. fast step: rank the codes (longer first, codes without letters last), strip distributor decorations ("595-",
     "-ND"), drop lot/date/quantity fields and URLs. A heuristic always runs; when agents are available, the new
     `part_detector` profile (gemini flash lite, 12 s timeout, no retries; prompt in `agents.prompts.part_detector`)
     confirms which codes are part numbers.
  2. one candidate opens the component window directly, several open a list ("Found by the scan" + "Similar in the
     index").
  3. details are filled in the background (thread pool, the same `analyse()` as the indexer, nothing is stored);
     the app polls `GET /lookup/{id}` every second.
  4. "+" (component window and every card) stores the preview in the index (`POST /lookup/{id}/add`).
- The indexer was split into `analyse()` (pure) and `store_analysis()` for this.
- Scan priority also decides ties: the server's search sort and the app's proposal prefer the hit from the longer code
  that contains letters.

## Verification
- Server: 28 pytest tests (new `tests/test_plan8.py`: single PCB tag, facets / consistency / typed text, ranking and
  heuristic, preview → add).
- App: `flutter analyze` clean, 3 unit tests (new: scan priority), web release build.
- Headless Chrome against a copy of the real database (agents off): side bar, parametric page (type → facets → narrowing
  with 0603 / 10V), scanner with generated Code128 labels (one code → component; four codes → list without the lot and
  date codes, "+" → indexed), BOM list with the version block, BOM viewer with the part-number links and the PCB "Change".
- Not checked visually: the highlighted rows, "Price (PLN)", the crossed-out unavailable value, and the live lookup with
  the agent switched on (needs OPENROUTER_TOKEN).

## Follow-up (same day)
- **Shadows:** Flutter's elevation shadows are hardly visible (above all on web), so cards now draw Material
  2019 key + ambient box shadows themselves (`widgets/shadow_card.dart`: `ShadowCard`, `elevationShadow`). All cards
  use it, and cards have no outline. App bar elevation 4 with a black shadow; side and bottom bars use level 4.
  Config: `theme.card_shadow_level` 2, `bar_shadow_level` 4, `shadow_strength_light` 1.2, `shadow_strength_dark` 4.0
  (black on near-black needs a stronger shadow). Dark surfaces: background `#121212`, cards `#282828`; light page
  background `#F1F3EF`.
- **Parametric search:**
  - The Type card has a text field that filters the type chips; Enter picks the exact name or the first match.
  - Every card header has a clear button, enabled while the parameter (or type) is in use.
  - A search with exactly one result opens that component directly.
- **Edit dialog** (BOM / purchase): fields follow the viewer: name, dates, creator and contact, description, then
  supplier, invoice / order / customer numbers, receiver, currency (`orderedMeta`, shared with the viewer header).
- Checked in headless Chrome: home and BOM list in light and dark; "cap" + Enter → Capacitor; 1206 + 10V → one result
  → component page; purchase edit dialog order.
