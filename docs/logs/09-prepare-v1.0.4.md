# Plan 13 - prepare v1.0.4

## Small features and fixes
| Item | Done |
|---|---|
| Search in the filter card headers, a more visible cross | every filter card header has a search field that narrows its list (selected entries stay visible). The clear cross is bigger (20 px) and, while there is something to clear, sits on a tinted circle with an outline; it clears the selection and the search text. The header is the shared `FilterCardHeader` (`app/lib/widgets/filter_card.dart`), also used by the parametric search, which gets the same cross and a selected count |
| Coloured filter card headers | as in the parametric search: `primaryContainer` header with the title and the number selected |
| Too many filter cards | the cards share the width while each gets at least `browser.filter_card_min_width` (220 px); otherwise they keep that width and the row scrolls sideways, with edge shadows and an always visible scrollbar (`ScrollShadows(scrollbar: true)`). A purchase list has 4 cards (Project, PCB, Person, Supplier), so on a phone it scrolls |
| Filter block animation | `Reveal` (`widgets/common.dart`): the filter cards and the search field slide open and closed (height + fade, `theme.reveal_ms` 220 ms) |
| Divider under the filter block | a full-width divider separates the filter / search block from the list |
| "Document date" sort | the server sort was right, but with few documents it often gives the same order as the upload date and the page never showed the active sort. Now a line above the list shows the count and the active sort ("Document date, newest first"); a tap reverses the order. The sort menu has explicit order entries (newest / oldest first, A to Z / Z to A). Dates are read from more formats: the first date anywhere in the text, `17.11.2026 r.`, `2026-11-17T10:00`, `17 listopada 2026`, `3 paź 2026`, `Nov 17, 2026` |
| Document date descending by default for purchase lists | `default_sort` in the type manifest (`purchase`: `document_date`); the app starts with it, the server uses it when no sort is given |
| Purchase lists: assign tags | the server already accepted project / PCB tags on purchase lists, but the app cached the document type for the whole session, so a running app kept an old type without the Project tag. The list page now asks the server for the type each time it opens. The server must run the plan 12 version or newer |
| Purchase list filters: person, supplier | `value_filters` in the type manifest (`purchase`: `creator` "Person", `supplier` "Supplier"). `GET /api/docs/{type}/filter-values` lists every value of the latest document versions with its count; spellings that differ only in case or spacing are one entry, shown in the most common spelling. `GET /api/docs/{type}?values={"creator":[...],"supplier":[...]}` filters by them (case and spacing ignored). Shown as tags in two more filter cards |
| Manual component tags in the tag lists | the "Assigned tags" block is gone. The Project and PCBs sections of a component show `automatic tags │ manual tags (+)`: the tags from its documents, a divider, the tags assigned by hand (with a cross), and a round (+) that opens the tag picker |
| Drag and drop onto the BOM / purchase list pages | the whole page is a drop target (PC and web): a dropped file opens the upload window with the file already selected. While dragging, the page shows "Drop to add a BOM / a purchase list"; files of other types are refused with a message. Only the page on top takes drops. The "Add" row says "or drop a file here" |
| Document viewer buttons | download, edit and delete are concave buttons: download with a primary-coloured arrow and outline, edit neutral, delete red (icon and outline). The delete confirmation button is red too |

## UI: concavity
A block that must be recognisable on top of a card gets a darker, uncoloured fill, an outline and rounded edges
(`app/lib/widgets/concave.dart`: `Concave`, `concaveDecoration`, `concaveButtonStyle`; colours
`theme.light_concave`, `light_concave_outline`, `dark_concave`, `dark_concave_outline`). Used only where it helps:
- text blocks that had only an outline: the file select box of the upload window;
- info blocks that were plain: the document details (file, numbers, rows) in the viewer, the component
  specification table;
- icons and buttons "in the air": the component type icon tile, the download button of a document row, the viewer
  actions, the version selector, the sort line above the list, "Re-index", the (+) of the component tags.

## Checks
- server: 36 tests pass (new `tests/test_plan13.py`: the new date formats, the manifest's `value_filters` /
  `default_sort`, the default sort without a `sort` parameter, person and supplier filters ignoring case and
  spacing, `filter-values` with counts).
- app: `flutter analyze` clean; 12 tests pass (new `test/doc_type_test.dart`: the manifest with and without the new
  fields, `Reveal` opening and closing).
- web build against a test server (port 8431, four more purchase lists with different people, suppliers and date
  formats), headless Chrome at 400 px:
  - purchase lists open sorted by document date, newest first; a tap on the sort line gives oldest first
    (Jan 9, Mar 27, Apr 5, Aug 30, Nov 17);
  - the filter cards (Project, PCB, Person, Supplier) scroll sideways with a scrollbar and an edge shadow;
    selecting "Mouser Electronics" also finds "MOUSER ELECTRONICS"; the card search narrows the list and keeps the
    selected entry; the count shows in the header and on the filter button;
  - a PDF dragged over the page shows "Drop to add a purchase list", dropping it opens the upload window with the
    file selected (Project and PCB tag fields present);
  - document viewer: green download, neutral edit, red delete; details in a concave block;
  - component window: `proj1 │ Drone (+)` after adding a manual tag next to the automatic one; dark mode.

## Fixes after review
| Item | Done |
|---|---|
| "Document date" sort still wrong in the UI | the sort itself was right on the current server (checked again), so two things made it look wrong: (1) the dates were shown as written on each document (`17 lis 2026`, `27-MAR-26`, `Jan 9, 2026`), which cannot be compared by eye; now every summary has `dates` (the `*_date` fields read as YYYY-MM-DD) and the list and viewer show those, falling back to the text when it cannot be read (the edit dialog keeps the text); (2) a server older than this version ignores `sort=document_date` and sorts by upload date while the app says "Document date". The app now recognises such a server (no `default_sort` in the type manifest): the option is not offered and the list says "Update the server to sort by document date" |
| Search / filter / sort icons | concave buttons (`ConcaveIconButton`) in the app bar of the document lists; an open search or filter panel tints its button |
| New component in the index | the "Add component" button is concave with a primary-coloured (+); the parametric search button next to the search field is concave too |
| Text fields | in the concavity style through the theme (`inputDecorationTheme`: concave fill and outline), so all of them, the filter card search fields included |
| System / Light / Dark | `segmentedButtonTheme`: unselected segments are concave, darker than the Appearance card |
| App version in Settings | plain centered text under the cards: `app_info` from `config.json` ("AGH SpaceSystems · ELE app\nv{version}") with `{version}` = `app_version`. `build.sh --release` (also through `build.ps1`) writes the release version to `app_version` together with `pubspec.yaml`, restores both if the build fails and commits both |
| Main page bar in a portrait window | the side bar is used only while the window is wider than tall; a desktop window made taller than wide switches to the bottom bar (and back) while resizing |

Checks: server 37 tests pass (new: normalized `dates` in the list and the viewer); app `flutter analyze` clean,
14 tests pass (new: `serverSortsDates`, `DocSummary.date`, `appInfo`).
