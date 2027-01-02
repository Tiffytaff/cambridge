# cam2stream on Windows

What cam2stream does, FTP for any camera or stream for Reolink: see the
[project page](https://github.com/Tiffytaff/cam2stream#readme). Each camera gets an RTSP address for Blue Iris
(`rtsp://<IP>:8554/<name>`), chosen per camera with `upload_type = "ftp"` or `"rtsp"`.

## Installation

1. Install Python from python.org (tick "Add python.exe to PATH").
2. Download `cam2stream-win-<version>.zip` from the
   [releases page](https://github.com/Tiffytaff/cam2stream/releases/latest) and unpack it, e.g. to `C:\Progs`
   (gives `C:\Progs\cam2stream`).
3. Double-click `setup.bat` in the folder. It creates `.venv`, downloads ffmpeg and
   MediaMTX (fixed versions, checksum verified) and creates `cam2stream.toml`.
   Without internet: put `ffmpeg\bin\ffmpeg.exe` (with `ffprobe.exe`) and
   `mediamtx\mediamtx.exe` there yourself; existing files are not replaced.
4. Adjust `cam2stream.toml`. Passwords are not in it, only the name of the environment
   variable (`password_env`). Set it with `setx REOLINK_CAM_PWD "..."`, then open a new
   window or sign in again.

## Update

Quit cam2stream (icon next to the clock, Quit), unpack the new zip into the same folder and
let it replace the files, then run `setup.bat`. `cam2stream.toml`, `.venv`, `ffmpeg`,
`mediamtx` and the data stay; they are not in the zip.

## Starting

`start.bat`: icon next to the clock (click = show/hide console, right-click = log, folder,
Quit). Settings and data are in the folder of `start.bat`.

With a console: `.venv\Scripts\python.exe cam2stream.py --terminal`. Parameters:
- `--terminal`: the console stays visible, no icon
- `--config <file>`: settings (default: `cam2stream.toml` next to `cam2stream.py`)
- `--data <folder>`: ftp_upload, black files, generated MediaMTX config, log; relative paths
  in the settings count from here (default: folder of `cam2stream.py`)

The settings are explained in `cam2stream.example.toml`; changes take effect after a restart.
Settings, Blue Iris and what to check when nothing shows up:
[setup in detail](https://github.com/Tiffytaff/cam2stream/blob/main/docs/setup.md).

## In the repository

The program is in `..\cam2stream`, here is only what Windows needs. `setup.bat` and
`start.bat` also work here: they take the program from `..\cam2stream` and an existing
`..\.venv`.

The zip for users is built at a release, see "Release" in [DEVELOPMENT.md](../DEVELOPMENT.md#release).
