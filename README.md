# ele toolkit

Toolkit for the electrical-engineering workshop: BOM storage, purchase lists, a component index built in the
background, and a barcode component scanner. Flutter client (Android / iOS / web / desktop) + Python server.

```
app/      Flutter client                                   (submodule ele-app)
server/   FastAPI server (SQLite, background indexer, zxingcpp decoding)   (submodule ele-app-server)
release/  built packages (not in git; attached to the GitHub release of each tag)
docs/plan/   requirements      docs/logs/   implementation logs and decisions
```

## Secrets
The server and the app each have their own `.env` (never committed), made from the template next to it:

- `server/.env` from `server/env.example`:
  - `ELE_CLIENT_KEY`: the handshake key shared with the app.
  - `ELE_SUPERUSER_PASSWORD_HASH`: sha256 hex of the super-user password:
    `python -c "import hashlib,getpass; print(hashlib.sha256(getpass.getpass().encode()).hexdigest())"`
  - `OPENROUTER_TOKEN`, and optionally `MOUSER_API_KEY`, `DIGIKEY_CLIENT_ID` / `DIGIKEY_CLIENT_SECRET`.
- `app/.env` from `app/env.example`: the same `ELE_CLIENT_KEY`, and `ELE_SERVER_URL` (the default server). Both
  are compiled in by `build.sh` / `build.ps1` and can be changed in the app's Settings.

All other settings are in `server/config.json` and `app/assets/config.json`. The app config has public
placeholders for the defaults (`default_server_url` `127.0.0.1:8420`, `default_client_key` `12345`), used only
when the build has no `app/.env`. The server reads `ELE_CLIENT_KEY` only from `.env` (it warns at start if
that key is still the placeholder `12345`).

## Server
Development:
```
cd server
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Linux: .venv/bin/pip
.venv/Scripts/python -m src          # http://127.0.0.1:8420, API docs at /docs
.venv/Scripts/python -m pytest tests
```
Deployment on Linux (systemd, Tailscale funnel):
```
sudo server/deploy/install.sh                       # -> /opt/ele-app/server, services ele-server + ele-exposure
sudo /opt/ele-app/server/deploy/exposure.sh funnel  # public HTTPS https://<host>.<tailnet>.ts.net
sudo /opt/ele-app/server/deploy/exposure.sh serve   # tailnet only
sudo /opt/ele-app/server/deploy/exposure.sh direct  # plain 0.0.0.0:8420 for a normal DNS name / reverse proxy
```
`install.sh` only uses paths relative to the server folder, so it also runs from a standalone checkout of
ele-app-server (`sudo ./deploy/install.sh`, any folder name). `ELE_DEST=/some/dir` installs elsewhere; the systemd
units are templates (`@SERVER_DIR@`) filled in with that folder. Updating keeps `data/`, `.venv` and the local
`config.json` (new keys are merged in). The secrets come from the `.env` next to `config.json` in the checkout: it
is copied to the install folder (a different installed one is kept as `.env.bak`); without it the installed `.env`
stays, or `env.example` is used on a first install.

## App
Flutter SDK: `C:\src\flutter\bin` (add to PATH). Then:
```
cd app
./build.sh run                 # flutter run with key + URL from app/.env
./build.sh web | apk | ios | windows | linux | macos   # one build, copied into ../release (no commit)
./build.sh --release [apk,windows,linux] [--version 1.2.0]   # a release
```
`--release` sets the version in `app/pubspec.yaml` (`--version`, or else the minor version +1: 0.1.3 -> 0.2.0; the
build number always +1) and the same version as `app_version` in `app/assets/config.json`, shown at the bottom of
Settings through `app_info` ("AGH SpaceSystems · ELE app" / "v1.0.4"). `app/` must be committed first (except `pubspec.yaml`), so the tag matches what was built;
`--allow-dirty` skips that check. Then it builds the platforms (default: apk + this host's desktop, on Windows also
linux when WSL has Flutter in `~/flutter`) into `release/` (ignored by git), commits the version bump in `app/` and
the new `app` pointer in the main repo as `v<version>`, and tags that commit `v<version>` (annotated). Nothing is
pushed: `git -C app push`, then `git push --follow-tags`, and attach the files from `release/` to the GitHub release
of the tag. When a build fails, the old version is put back and nothing is committed.

Release files: `ele-app-v<version>.apk`, `…-windows-x64.zip`, `…-linux-x64.tar.gz`, `…-web.zip`. On Windows
`build.ps1` builds apk / windows / web the same way, and `build.ps1 --release …` runs `build.sh` with Git's bash.
The Linux build on Windows runs in WSL (`app/tool/build_linux_wsl.sh`, on a copy in `~/ele-build/app`; WSL needs
Flutter and `clang cmake ninja-build pkg-config libgtk-3-dev liblzma-dev rsync`).

The app icon comes from `app/assets/icon/*.svg`: the full icon, the Android adaptive foreground and
background, and `app_icon_small.svg` (the chip shape itself, dark, with a white rocket) for sizes up to 64 px. The current design
is `versions/app_icon_v13.svg` / `app_icon_v13_small.svg` (older designs are in `versions/`). After changing an
SVG run `python tool/icons.py` in `app/` (needs Pillow and Chrome, `--chrome` / `--dart` if they are not found).
It renders the SVGs, runs `dart run flutter_launcher_icons`, then puts the small design into every icon file of
at most 64 px and builds the Windows `.ico` with sizes from 16 to 256 px.

The server URL and client key can also be changed in the app under Settings.

## Adding things
- New tool: a server router + an entry in `server/src/tools.py` and `config.json -> tools.enabled`; a page +
  `ToolDef` in `app/lib/tools/registry.dart` and its id in `app/assets/config.json -> home_layout`.
- New document database: one `DocumentType` (with a parser) registered in `server/src/documents/types.py`. The browser,
  upload, viewer, tags, versions and indexing are generic, so the client only needs a `DocBrowserPage(typeId: ...)` tool entry.
- New component data source: a class in `server/src/components/sources.py`, added to `SOURCES`.
- Agent use: `from src.agents import Agent` with a profile from `config.json -> agents.profiles`.
