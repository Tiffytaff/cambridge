# Setup in detail

Installation is in [win/README.md](../win/README.md) and [docker/README.md](../docker/README.md).
This page covers what comes after: the settings, Blue Iris and what to check when
nothing shows up.

## Settings

The settings are in `cambridge.toml`, a copy of
[cambridge.example.toml](../cambridge/cambridge.example.toml), where every key is explained.
Each `[[camera]]` is one camera in Blue Iris, with one source: `upload_type = "ftp"` or
`"rtsp"` and the block of that source below it. The smallest working entries:

```toml
[[camera]]                     # clips uploaded via FTP
name = "doorbell"              # address: rtsp://<PC>:8554/doorbell
upload_type = "ftp"

[camera.ftp]
width = 2048                   # width, height, fps and codec as in the camera's clips
height = 2048
fps = 15
codec = "h264"
match = "Doorbell_"            # start of the uploaded file names
transcode = true               # needed if the camera sends H.265 or another size

[[camera]]                     # live stream on an event (Reolink)
name = "garden"
vendor = "reolink"
upload_type = "rtsp"

[camera.rtsp]
width = 1920
height = 1080
fps = 15
codec = "h264"
ip = "192.168.1.20"            # Home Hub, NVR or camera
user = "admin"
password_env = "REOLINK_CAM_PWD"   # NAME of the environment variable with the password
path = "/Preview_01_main"
```

Only the block named by `upload_type` is required and read. The other one is optional: with
both in the entry, changing that one word switches the source. `width`, `height`, `fps` and `codec` directly below
`[[camera]]`, as up to v0.2, still work; a value in the block of the source goes first.

Where the values come from:

| Key | Where to find it |
|---|---|
| `name` | Your choice: letters, digits, `-` and `_`. It becomes the end of the RTSP address. |
| `vendor` | Brand of the camera, needed for the live stream because the events come from it. Only `"reolink"` so far, which is also the default. FTP works with any brand and ignores it. |
| `width`, `height`, `fps` | The camera's recording settings in the app (resolution, frame rate), or the properties of an uploaded clip. |
| `codec` | `h264` unless your video software shows H.265; with `transcode = true` cambridge converts. |
| `match` | The start of the file names the camera uploads; look into `ftp_upload` after a first upload. Reolink uses the camera's name from the app. |
| `channel` | Position of the camera on the hub or NVR, counted from 0; a camera without hub is 0. Default 0. A wrong value stops cambridge with a log line that lists the channels with their names from the app, e.g. `0 = Magic 1, 1 = Magic 2`. |
| `path` | Stream path on the device: `/Preview_01_main` for channel 0, `/Preview_02_main` for channel 1, and so on; `_sub` instead of `_main` for the smaller stream (untested). It has to belong to the same camera as `channel`: events come by channel, the video by path, and cambridge does not check that they match. |
| `types` | Events that start the stream. Default `["people", "dog_cat"]`; also `vehicle`, `visitor` (doorbell), `motion` and what else the device reports. |

All stream cameras with the same `ip`, `user` and password share one connection to the hub
or NVR; `channel` tells them apart.

The password is set as an environment variable, never in the file: on Windows
`setx REOLINK_CAM_PWD "..."` and open a new window; in Docker in `docker/.env`.

## Blue Iris

Add a new camera per `[[camera]]` entry. In "Network IP camera configuration":

| Setting | Value |
|---|---|
| Address | `rtsp://` and `<PC>:8554/<name>`: `127.0.0.1` on the same PC, otherwise the address from the log line "address for Blue Iris on another PC" |
| User, Password | Not needed: cambridge has no RTSP password and ignores what is entered |
| Make, Model | Generic/ONVIF, `*RTSP H.264/H.265/MJPG/MPEG4` |
| Media/video/RTSP port | 8554 (`rtsp_port`) |
| Main | (default), shows `/<name>` |
| Sub | (none) |
| Audio | RTSP, or (none) with `[black] audio = false` |
| Receive buffer | 20 MB |
| Use RTP/UDP ports | Off: cambridge only offers TCP |
| Send RTSP keep-alives | Off |
| Use RTSP/stream timecode | On |
| Skip initial MAC, HTTP, DNS reachability tests | On |
| ONVIF options (refresh profiles, trigger events) | Off: cambridge has no ONVIF |

Tested with Blue Iris and these values.

## When nothing shows up

All messages are in `cambridge.log` in the data folder (Windows: next to `cambridge.py`,
Docker: `docker compose logs`).

- **No picture at all in Blue Iris:** is cambridge running, and does the address end with
  the camera's `name`? The log shows "address for Blue Iris" for every camera. From another
  PC `rtsp_listen` has to be `"0.0.0.0"`.
- **Only black, no clips (FTP):** does an upload arrive in `ftp_upload`? If not, check the
  address and port in the app and the Windows firewall (port 2121 and 30000-30010). If the
  file is there, its name has to start with `match`.
- **Uploads fail, "WinError 10022" in the log:** Windows has reserved the passive ports
  (Hyper-V, WSL or Docker, for example). `netsh interface ipv4 show excludedportrange
  protocol=tcp` lists the reserved ranges; choose `passive_ports` outside of them (and in
  `docker-compose.yml` too).
- **Only black, no stream (Reolink):** the log shows every event with "(ignored)" when it is
  not in `types`, and "buffer thrown away" when no wanted event followed in `buffer_seconds`.
  No events at all: check `ip`, `user` and the password variable.
- **The picture freezes or the camera keeps reconnecting:** `width`, `height`, `fps` and
  `codec` have to match the clips, or set `transcode = true`.
