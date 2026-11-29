# 02 — Server implementation

## Layout (`server/`)
```
config.json                 all tunables / magic values (no secrets)
src/settings.py             config.json + secrets from env/.env
src/auth.py                 handshake, sessions, super user
src/db.py                   SQLite schema
src/jobs.py                 background queue + worker thread
src/tags.py                 tags API (project / pcb / version / purchase)
src/documents/              modular document DB
    types.py                registry: one DocumentType per tool (bom, purchase) -> add new ones here
    service.py, router.py   generic storage, versions, browse/filter/sort, view, edit, delete
    parsers/bom_parser.py   xls/xlsx/csv/txt/xml -> grid -> header detection by synonyms
    parsers/purchase_parser.py  PDF, keyword/coordinate based
src/components/             component index
    extract.py              deterministic classification + parameter regexes
    sources.py              Mouser / DigiKey official APIs (optional)
    indexer.py              job handlers: data prep -> sources -> agents -> store, image <= 200 px
    search.py               scored search (scanner + text)
src/agents/__init__.py      universal OpenRouter agent module (profiles in config.json)
src/scanner/decode.py       zxingcpp pipeline + ECIA label parsing + filters
src/admin.py                super user: config, logs, jobs, status
src/tools.py                tool registry (server side)
deploy/                     systemd units, install.sh, exposure.sh
tests/                      pytest (19 tests, isolated temp config)
```

## Notes on the parsers
- BOM: the header row is the row (within the first 40) matching the most column synonyms. Columns are mapped
  to the universal fields; unknown columns (Footprint, LibRef...) are kept in `extra`. Both examples (xlsx, Altium
  XML) give the same 55 rows. For xlsx with several sheets, the sheet with the best header is used.
- BOM versions: documents with the same name (case-insensitive) form a *family*. The browser shows the newest
  version; renaming renames the family; deleting removes one version only.
- Purchase PDF: header fields are found by label phrases (PL + EN) and a value pattern, either right of
  the label or below it. Parties come from the block under Sprzedawca/Odbiorca/Bill To. Items come from the table
  whose header contains item keywords. VAT/PKWiU/TARIC/discount columns and lines are ignored. Cells that
  pdfplumber merged across rows (Faktura1) are split by line counts.
  - Faktura1.pdf: invoice no., dates, seller, buyer and 4 items with BTC catalogue numbers all parse.
  - faktura2.png (Mouser) is an image. The table logic is unit-tested on the same structure
    (`test_purchase_mouser_style_table`). A real Mouser PDF has not been tested yet.
  - Scanned PDFs without a text layer are rejected with a clear message (OCR not implemented).
- The purchase identifier (invoice no., else order no.) automatically becomes a `purchase` tag.

## Indexing
- A document upload enqueues `index_document`. Rows → component (key = normalized MPN). Supplier numbers are
  stored as aliases. Generic library names (`RES-2`, `CAP-NP-2`, `Resistor`, `JUMPER`) do **not** become components.
- A scanned ECIA label with a `1P` (manufacturer part) field that is unknown creates a component and enqueues
  `index_component`. `P` (customer part) is not trusted for this: the samples carry `C2` and `R16` there.
- Agent steps (classifier → summarizer) run only if `agents.enabled` and `OPENROUTER_TOKEN` are set. Keyword
  results fill fields the agent left "Unknown". The default model is `google/gemini-2.5-flash-lite`
  (config `agents.profiles`). Change it there if that id is not valid on OpenRouter.
- Status per component: `indexed` (confirmed by an online source or the agent), `partial` (offline extraction only), `no_data` (nothing known yet),
  `failed` (error), `pending`. `partial`/`no_data`/`failed` are retried after 72 h on the next upload that mentions them.

## Scanner decoding
- Constants of test.py are now fractions of the frame (`scanner.*` in config.json); frames > 1280 px are downscaled.
- Added: a second contour pass on the frame rotated 90° (vertical codes), and 2× upscaling of crops that
  decode nothing. Together these recover `667-ECA-2AM220` (img 2) and `708-CSR1206FKR500` (img 3),
  which test.py misses. All 4 samples now yield their part number. Each frame takes about 90 ms on the dev PC.
- ECIA/ANSI MH10.8.2 Data Matrix (`[)>␞06␝...`) is split into fields before the "unreadable characters" filter.
- Optional `crop_portrait` crops the frame to the centred 3:4 vertical rectangle shown in the mobile preview.

## Search scoring
exact (100) and normalized-exact (95) both count as **exact**, which stops the scanner. Below that:
distributor prefix/suffix stripped (90), scanned ⊂ name (≤70), name ⊂ scanned (≤60), 1/2/3 edits (50/40/30),
and a long common prefix. There is a bonus per extra scanned string that hits the same component. All weights are in `config.json → search`.
