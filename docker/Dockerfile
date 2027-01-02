# cam2stream in one container: the program, ffmpeg (static build) and MediaMTX (official image).
# Build from the repository root (or the unpacked docker zip):
#   docker build -f docker/Dockerfile -t cam2stream .
# or in docker/:  docker compose up -d --build

FROM bluenviron/mediamtx:1.22.1 AS mediamtx
# not Debian's ffmpeg 7.1: it gets no sound from the stream of a Reolink hub, and the clip
# then starts only when it is already over
FROM mwader/static-ffmpeg:9.1-1 AS ffmpeg

FROM python:3.15-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends tzdata \
 && rm -rf /var/lib/apt/lists/*
COPY --from=ffmpeg /ffmpeg /ffprobe /usr/local/bin/
# MediaMTX is a single static program; cam2stream starts it and writes its config
COPY --from=mediamtx /mediamtx /usr/local/bin/mediamtx
WORKDIR /app
COPY cam2stream/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY cam2stream/cam2stream.py cam2stream/reolink.py cam2stream/cam2stream.example.toml ./
ENV PYTHONUNBUFFERED=1
# RTSP for Blue Iris, FTP control, FTP passive data
EXPOSE 8554 2121 30000-30010
# /config: cam2stream.toml (read only)   /data: uploads, black files, MediaMTX config, log
CMD ["python", "cam2stream.py", "--terminal", "--config", "/config/cam2stream.toml", "--data", "/data"]
