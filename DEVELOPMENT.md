# Development

For users: installation is in [win/README.md](win/README.md) and
[docker/README.md](docker/README.md). This page is for working on cam2stream itself.

## Folders

| Folder | Contents |
|---|---|
| `cam2stream/` | The program, once for all environments: `cam2stream.py`, `reolink.py` (everything that only works with Reolink cameras), `tray.py` (icon next to the clock, Windows only), `cam2stream.example.toml` (all settings explained), `tests/` |
| `win/` | Windows: `setup.bat`, `start.bat`, `get_tools.py`. Instructions in [win/README.md](win/README.md) |
| `docker/` | Docker: `Dockerfile`, `docker-compose.yml`. Instructions in [docker/README.md](docker/README.md) |
| `sampleclips/` | Sample clips for testing, not in Git |

## Tests

```
.venv\Scripts\python.exe -m unittest discover -s cam2stream\tests -v
```

`test_config.py` needs nothing but Python (under 1 s). `test_bridge.py` starts real ffmpeg
and MediaMTX (about 20 s): an FTP upload with login and a stream clip with a simulated hub.
ffmpeg and MediaMTX are looked for in `win\ffmpeg`, `win\mediamtx` or the search path, or
given with `CAM2STREAM_FFMPEG` and `CAM2STREAM_MEDIAMTX`; if they are missing, `test_bridge.py`
is skipped. The tests use the ports 8591, 2191, 8599 and 30120-30130.

## Release

On GitHub under Releases → "Draft a new release", create a new tag such as `v1.0` on `main`
and publish. GitHub then builds (`.github/workflows/release.yml`) `cam2stream-win-1.0.zip`
and `cam2stream-docker-1.0.zip` with `make-zip.ps1` and attaches them to the release. Only
publishing a release starts this; pushing a tag alone does nothing. The Docker zip contains
everything needed to build the image (program, Dockerfile, Compose file, templates).

Building the zips locally: `powershell -ExecutionPolicy Bypass -File make-zip.ps1` puts both
into `dist\`. Version: tag `v*` on the commit, otherwise the commit id, or `-Version 1.0`.
The script reports uncommitted changes.

## Download statistics

`.github/workflows/download-stats.yml` notes once a day how often the release zips were
downloaded: `downloads.csv` on the branch `stats`, one row per change. `date` is the day of
the check (UTC), so the downloads happened in the day before it. GitHub has neither the exact
time nor who it was. The branch `stats` is never merged.
