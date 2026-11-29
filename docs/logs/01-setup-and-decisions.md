# 01 — Setup and key decisions

Date: 2026-11-28

## Environment
- Flutter was not installed. Installed the stable SDK (Flutter with Dart 3.14) into `C:\src\flutter`, with the user's approval.
  It is not on PATH; use `C:\src\flutter\bin\flutter` or add it to PATH.
- Flutter 2026 scaffolds Material as the separate package `material_ui` (`import 'package:material_ui/material_ui.dart'`).
- Server: Python 3.12 venv in `server/.venv`, pinned dependencies in `server/requirements.txt`.

## Decisions (and why)
| Topic | Decision | Reason |
|---|---|---|
| Server stack | FastAPI + uvicorn + SQLite (WAL) | ≤ 20 clients; zero-ops DB; Python needed anyway for zxingcpp/pdf/xlsx parsing |
| Background work | one worker thread + `jobs` table | indexing never blocks requests; history is kept for the super user |
| Barcode decoding | **server-side** (chosen by the user) | plan 5 contradicts itself (client-side scan vs. Python zxingcpp). The client captures frames and owns the filter queue and search loop; the server runs the zxingcpp pipeline from test.py |
| Handshake | HMAC-SHA256 challenge–response with a shared client key → bearer session token | the key never travels; TLS comes from tailscale funnel/serve |
| Super user | password elevates a session for 1 h; dropped when the client stops pinging for 120 s ("disconnect") | plan 6 |
| Secrets | `.env` only (`env.example` is the template, `.env.*` names are blocked by the repo's deny rules) | config.json must not hold confidential data; `PUT /api/admin/config` refuses any value equal to a secret |
| Client credentials | compiled in with `--dart-define` from `.env` by `app/build.sh`; can be overridden in Settings | "client app knows the credentials" without putting them in config files |
| Exposure | `config.json → exposure.mode` = funnel / serve / direct, switched by `server/deploy/exposure.sh` | plan 1: easy switch between the tailnet funnel and a default DNS name |

## Component data sources (plan 4 research)
- Probing JLCPCB's parts endpoint worked technically, but it is an undocumented internal API. The permission
  classifier blocked further use, and building on it would be fragile, so it is **not used**.
- LCSC's search endpoint returns 403 (Akamai). Plain web search engines (DuckDuckGo HTML) give bot challenges.
- Implemented sources: the **official Mouser Search API** and the **DigiKey Product Information v4 API**. Both have free
  developer keys and stay disabled until the keys are in `.env` (`MOUSER_API_KEY`, `DIGIKEY_CLIENT_ID/SECRET`).
- Without keys the indexer still works offline. It extracts from every document row describing the part
  (description, footprint, designators). Unfilled template fields become "Unknown", as the plan says ("better unknown than wrong").
