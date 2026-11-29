# 03 — App implementation and verification

## Layout (`app/lib`)
```
main.dart, home_page.dart       tool cards (layout from assets/config.json -> home_layout) + info bar
core/   config.dart              assets/config.json + --dart-define credentials
        theme.dart               green M3 theme, neutral dark grey, radius 12, 1 px lines, small shadows
        api.dart                 HTTP client, HMAC handshake, auto re-handshake on 401
        app_state.dart           theme, connection, super user (ping every 30 s keeps elevation alive)
        models.dart
widgets/ common.dart (SvgIcon, back-button AppBar, dialogs), tag_input.dart, file_select.dart
tools/  registry.dart            client tool registry (ids match server/src/tools.py)
        documents/               generic browser / upload / viewer, used by BOM storage + Purchase lists
        scanner/                 scanner page + scan_logic.dart (queue, proposal rules)
        components/              component window, index viewer
settings/ settings, super user (config editor, logs, background jobs), tag editor
assets/icons/*.svg              30 one-colour line icons (generated, 24x24)
```

## Behaviour notes / interpretations
- Info bar: bottom on mobile and web, top in the native desktop app (Windows/Linux/macOS).
- "Wide" layout (side-by-side, no sliding sheets) starts at 900 px (`desktop_breakpoint_px`).
- Document tiles: a tap opens the document, a long press or drag selects text (`SelectionArea` wraps the `InkWell`).
- Scanner queue: unique strings only, at most 15 (`scanner.queue_max`). On an exact match the loop stops and
  the window opens fully. If the queue fills without an exact match, the best result is proposed: "similar"
  when one component scores highest, a list to choose from on a tie.
  **Addition:** the same proposal is also made after 2.5 s without new codes. Otherwise a label with only
  3–4 codes would never fill the queue and would never propose anything (`scanner.propose_after_idle_ms`).
- Closing the result (drag down to the minimum or press ×) clears the queue and resumes scanning.
- Frames: `takePicture()` every ~350 ms, sent as JPEG; the server crops to the 3:4 portrait shown in the preview.
  This is simple and works on Android, iOS and web. A later optimisation would use `startImageStream` on mobile.
- The super-user pages close themselves when elevation ends (1 h timeout, or no ping for 120 s).
- Deleting tags (crosses) is only possible in super-user mode. Renaming and adding are open to everyone.

## Verification done (2026-11-28)
- Server: `pytest` — 19 tests pass. They cover the parsers on the real examples, a Mouser-style table,
  the extractor, decoding all 4 label photos, the handshake, BOM versions/browse/filter/edit/delete,
  purchase upload, indexing, links, search scoring, tags, super user (config edit, secret guard, logs, jobs, idle drop).
- App: `flutter analyze` is clean, the `flutter test` scan logic tests pass, and `flutter build web --release` succeeds.
- End to end: the real server (`python -m src`, background worker running) and the web build ran in headless
  Chrome. Seeded with bom1.xlsx + bom3.xml (two versions of one BOM) and Faktura1.pdf. Checked visually:
  home (light + dark, mobile + wide), BOM browser, upload window, BOM view with the component column, component
  index side-by-side, PC scanner (drop zone + Select file / Use camera), mobile text search → sliding component
  window with projects / PCBs / purchase links, super-user login, background jobs page.
- **Not verified here:** Android/iOS/desktop builds (no Android SDK or Xcode set up on this PC, Windows
  desktop needs Developer Mode for plugins); live camera scanning on a phone; tailscale funnel on a Linux
  host; Mouser/DigiKey/OpenRouter calls (no keys used). Those paths are implemented but have only run in unit
  tests or not at all.
