# ele toolkit

Toolkit for the electrical-engineering workshop: BOM storage, purchase lists, a component index built in the
background, and a barcode component scanner. Flutter client (Android / iOS / web / desktop) + Python server.

```
app/      Flutter client
server/   FastAPI server (SQLite, background indexer, zxingcpp decoding)
docs/plan/   requirements      docs/logs/   implementation logs and decisions
env.example  template for .env (secrets; never committed)
```

## Secrets
Create `.env` in the repository root from `env.example`:
`ELE_CLIENT_KEY` (handshake key shared by the server and the app), `ELE_SUPERUSER_PASSWORD_HASH` (sha256 hex of the
super-user password: `python -c "import hashlib,getpass; print(hashlib.sha256(getpass.getpass().encode()).hexdigest())"`), `ELE_SERVER_URL`
(compiled into the app as the default), `OPENROUTER_TOKEN` and, optionally, `MOUSER_API_KEY`,
`DIGIKEY_CLIENT_ID` / `DIGIKEY_CLIENT_SECRET`. All other settings are in `server/config.json` and `app/assets/config.json`.

## Server
Development:
```
cd server
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Linux: .venv/bin/pip
.venv/Scripts/python -m app          # http://127.0.0.1:8420, API docs at /docs
.venv/Scripts/python -m pytest tests
```
Deployment on Linux (systemd, Tailscale funnel):
```
sudo server/deploy/install.sh                       # -> /opt/ele-app, services ele-server + ele-exposure
sudo /opt/ele-app/server/deploy/exposure.sh funnel  # public HTTPS https://<host>.<tailnet>.ts.net
sudo /opt/ele-app/server/deploy/exposure.sh serve   # tailnet only
sudo /opt/ele-app/server/deploy/exposure.sh direct  # plain 0.0.0.0:8420 for a normal DNS name / reverse proxy
```

## App
Flutter SDK: `C:\src\flutter\bin` (add to PATH). Then:
```
cd app
./build.sh run                 # flutter run with key + URL from ../.env
./build.sh web | apk | ios | windows | linux | macos
```
The server URL and client key can also be changed in the app under Settings.

## Adding things
- New tool: a server router + an entry in `server/app/tools.py` and `config.json -> tools.enabled`; a page +
  `ToolDef` in `app/lib/tools/registry.dart` and its id in `app/assets/config.json -> home_layout`.
- New document database: one `DocumentType` (with a parser) registered in `server/app/documents/types.py`. The browser,
  upload, viewer, tags, versions and indexing are generic, so the client only needs a `DocBrowserPage(typeId: ...)` tool entry.
- New component data source: a class in `server/app/components/sources.py`, added to `SOURCES`.
- Agent use: `from app.agents import Agent` with a profile from `config.json -> agents.profiles`.
