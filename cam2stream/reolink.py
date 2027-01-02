"""Reolink: events and live stream of cameras on a Home Hub or NVR, or of cameras with RTSP.

What cam2stream.py uses from a vendor module (see VENDORS there):
  FIELDS        per upload_type the keys of the block [camera.<upload_type>] and their defaults
                (None = has to be there); 'password_env' and 'types' are required in every list
  set_up        puts the values of the block into the camera entry
  stream_url    address ffmpeg reads the live stream from
  watchers      coroutines that run until quit_requested is set and report the events:
                clips.update(active, new) and clips.wake(active)
This module must not import cam2stream.py: that one is running as the main program.
"""
import asyncio
import logging
from urllib.parse import quote

EVENT_PUSH = 33                   # message number of motion / AI / visitor events
SLEEP_PUSH = 145                  # message number of the online / sleep status of the cameras
RETRY_SECONDS = 30                # hub not reachable at the start: try again after this time,
RETRY_MAX_SECONDS = 300           # then twice as late each time, up to this

FIELDS = {
    "rtsp": {"ip": None, "user": None, "password_env": None, "path": None,
             "port": 554, "channel": 0, "types": ["people", "dog_cat"]},
}


def log(text, name=None):
    logging.getLogger("cam2stream").info(f"{name}: {text}" if name else text)


def set_up(camera, block):
    camera["ip"], camera["user"] = block["ip"], block["user"]
    camera["channel"] = block["channel"]
    camera["hub_path"], camera["hub_port"] = block["path"], block["port"]


def stream_url(camera):
    password = quote(camera["password"], safe="")     # special characters must be encoded in a URL
    return (f"rtsp://{quote(camera['user'], safe='')}:{password}@{camera['ip']}:"
            f"{camera['hub_port']}{camera['hub_path']}")


def watchers(cameras, clips_by_name, quit_requested):
    """One per hub: all cameras with the same ip, user and password share the connection."""
    hubs = {}
    for camera in cameras:
        hubs.setdefault((camera["ip"], camera["user"], camera["password"]), []).append(camera)
    return [run_hub(ip, user, password, group, clips_by_name, quit_requested)
            for (ip, user, password), group in hubs.items()]


def active_events(host, channel):
    """Names of all events that are active on this channel right now."""
    events = set()
    if host.motion_detected(channel):
        events.add("motion")
    if host.visitor_detected(channel):
        events.add("visitor")
    for kind in host.ai_supported_types(channel):     # e.g. people, vehicle, dog_cat
        if host.ai_detected(kind, channel):
            events.add(kind)
    return events


async def connect(ip, user, password, quit_requested):
    """Connect to a hub. After a reboot the network may not be ready yet, so try again,
    each time twice as late up to RETRY_MAX_SECONDS: a wrong password must not lock the hub."""
    from reolink_aio.api import Host
    wait = RETRY_SECONDS
    while not quit_requested.is_set():
        host = Host(ip, user, password)
        try:
            log(f"connecting to {ip} ...")
            await host.get_host_data()
            return host
        except Exception as error:
            log(f"no connection to {ip}: {error} - next try in {wait} s")
            try:
                await host.logout()
            except Exception:
                pass
        for _ in range(wait * 2):
            if quit_requested.is_set():
                break
            await asyncio.sleep(0.5)
        wait = min(wait * 2, RETRY_MAX_SECONDS)
    return None


def watch(host, camera, clips):
    """Register the event callbacks of one camera. Returns the function to call after subscribing."""
    name, channel = camera["name"], camera["channel"]
    if channel not in host.channels:
        names = ", ".join(f"{ch} = {host.camera_name(ch)}" for ch in host.channels)
        raise RuntimeError(f"{name}: no channel {channel} on {camera['ip']} - it has: {names}")

    last = active_events(host, channel)
    asleep = None
    stale = set()                 # still reported although the camera went to sleep

    def on_event():
        nonlocal last, stale
        reported = active_events(host, channel)
        stale &= reported         # valid again as soon as its end has arrived
        now = reported - stale
        new, gone = now - last, last - now
        last = now
        for event in sorted(gone):
            log(f"{event} end", name)
        for event in sorted(new):
            note = "" if event in clips.types else " (buffer only)" if event == "motion" else " (ignored)"
            log(f"{event} START{note}", name)
        clips.update(now, new)

    def on_sleep():
        nonlocal asleep, last, stale
        state = host.sleeping(channel)
        if state == asleep:
            return
        woke_up = asleep is True and not state     # not for the state found at the start
        asleep = state
        log("sleeping" if state else "awake", name)
        if woke_up:
            clips.wake(last)
        elif state and last:
            # a sleeping camera sees nothing: do not wait for an end that may never come
            stale |= last
            for event in sorted(last):
                log(f"{event} end (camera sleeps)", name)
            last = set()
            clips.update(last, set())

    host.baichuan.register_callback(f"events_{name}", on_event, EVENT_PUSH, channel)
    host.baichuan.register_callback(f"sleep_{name}", on_sleep, SLEEP_PUSH, channel)
    return on_sleep


async def run_hub(ip, user, password, cameras, clips_by_name, quit_requested):
    """One task per hub: all stream cameras with the same ip, user and password share it."""
    host = await connect(ip, user, password, quit_requested)
    if host is None:
        return
    try:
        starts = [watch(host, camera, clips_by_name[camera["name"]]) for camera in cameras]
        await host.baichuan.subscribe_events()
        for start in starts:
            start()
        log(f"ready - waiting for events of {', '.join(c['name'] for c in cameras)}")
        while not quit_requested.is_set():
            await asyncio.sleep(0.5)
    finally:
        try:
            await host.baichuan.unsubscribe_events()
            await host.logout()
        except Exception as error:
            log(f"logout of {ip} failed: {error}")
