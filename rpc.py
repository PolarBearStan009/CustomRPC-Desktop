#!/usr/bin/env python3
"""CustomRPC Desktop — Discord Rich Presence for macOS & Linux"""

import asyncio
import json
import os
import sys
import threading
import time
from pathlib import Path

try:
    import websockets
except ImportError:
    sys.exit("Missing dependency: run  pip install -r requirements.txt")

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config():
    if not CONFIG_PATH.exists():
        sys.exit(f"No config.json found. Copy config.json.example to config.json and fill it in.")
    with open(CONFIG_PATH) as f:
        return json.load(f)


class DiscordGateway:
    URL = "wss://gateway.discord.gg/?v=10&encoding=json"

    def __init__(self, token: str, presence: dict, status: str = "online"):
        self.token = token
        self.presence = presence
        self.status = status
        self._ws = None
        self._seq = None
        self._hb_interval = 41.25
        self._connected = False
        self._stop = False

    # ------------------------------------------------------------------ public

    def start(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._run())

    def stop(self):
        self._stop = True

    # ----------------------------------------------------------------- private

    async def _run(self):
        while not self._stop:
            try:
                async with websockets.connect(self.URL, ping_interval=None) as ws:
                    self._ws = ws
                    self._connected = False
                    await self._listen()
            except Exception as exc:
                print(f"[RPC] disconnected ({exc.__class__.__name__}: {exc}) — retrying in 5 s")
                await asyncio.sleep(5)

    async def _listen(self):
        async for raw in self._ws:
            msg = json.loads(raw)
            op = msg.get("op")
            if msg.get("s"):
                self._seq = msg["s"]

            if op == 10:                            # HELLO
                self._hb_interval = msg["d"]["heartbeat_interval"] / 1000
                asyncio.ensure_future(self._heartbeat_loop())
                await self._identify()

            elif op == 0 and msg.get("t") == "READY":
                self._connected = True
                print("[RPC] ready — setting presence")
                await self._send_presence()

            elif op == 1:                           # heartbeat request
                await self._heartbeat()

            elif op == 7:                           # reconnect
                print("[RPC] server requested reconnect")
                break

            elif op == 9:                           # invalid session
                print("[RPC] invalid session — check your token")
                self._stop = True
                break

    async def _heartbeat_loop(self):
        while self._connected or not self._stop:
            await asyncio.sleep(self._hb_interval)
            if self._ws and not self._ws.closed:
                await self._heartbeat()
            else:
                break

    async def _heartbeat(self):
        await self._ws.send(json.dumps({"op": 1, "d": self._seq}))

    async def _identify(self):
        payload = {
            "op": 2,
            "d": {
                "token": self.token,
                "properties": {
                    "$os": "windows",
                    "$browser": "Discord Client",
                    "$device": "desktop",
                },
                "intents": 0,
                "presence": {
                    "status": self.status,
                    "since": None,
                    "activities": [],
                    "afk": False,
                },
            },
        }
        await self._ws.send(json.dumps(payload))

    async def _send_presence(self):
        p = self.presence
        activity: dict = {
            "name": p.get("name") or "Custom App",
            "type": p.get("type", 0),
            "instance": False,
        }

        if p.get("application_id"):
            activity["application_id"] = str(p["application_id"])
        if p.get("details"):
            activity["details"] = p["details"]
        if p.get("state"):
            activity["state"] = p["state"]
        if p.get("type") == 1 and p.get("stream_url"):
            activity["url"] = p["stream_url"]

        assets: dict = {}
        if p.get("large_image"):
            assets["large_image"] = p["large_image"]
            if p.get("large_text"):
                assets["large_text"] = p["large_text"]
        if p.get("small_image"):
            assets["small_image"] = p["small_image"]
            if p.get("small_text"):
                assets["small_text"] = p["small_text"]
        if assets:
            activity["assets"] = assets

        if p.get("timestamp_start"):
            activity["timestamps"] = {"start": int(time.time() * 1000)}

        buttons = []
        for n in (1, 2):
            lbl = p.get(f"button{n}_label", "")
            url = p.get(f"button{n}_url", "")
            if lbl and url:
                buttons.append({"label": lbl, "url": url})
        if buttons and assets:
            activity["buttons"] = buttons

        payload = {
            "op": 3,
            "d": {
                "since": None,
                "activities": [activity],
                "status": self.status,
                "afk": False,
            },
        }
        await self._ws.send(json.dumps(payload))
        print("[RPC] presence updated")


# ------------------------------------------------------------------ tray icon

def _make_icon_image():
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 4, 60, 60], fill="#5865F2")
    d.rectangle([20, 26, 28, 44], fill="white")
    d.rectangle([36, 26, 44, 44], fill="white")
    return img


def run_tray(gw: DiscordGateway):
    import pystray

    def on_quit(icon, _):
        gw.stop()
        icon.stop()

    icon = pystray.Icon(
        "CustomRPC",
        _make_icon_image(),
        "CustomRPC Desktop",
        menu=pystray.Menu(
            pystray.MenuItem("CustomRPC Desktop", None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", on_quit),
        ),
    )
    icon.run()


# ----------------------------------------------------------------------- main

def main():
    config = load_config()

    token = config.get("token", "")
    if not token or token == "YOUR_DISCORD_USER_TOKEN_HERE":
        sys.exit("Set your Discord user token in config.json")

    gw = DiscordGateway(
        token=token,
        presence=config.get("activity", {}),
        status=config.get("status", "online"),
    )

    gw_thread = threading.Thread(target=gw.start, daemon=True)
    gw_thread.start()

    try:
        import pystray
        from PIL import Image
        run_tray(gw)
    except ImportError:
        print("[RPC] pystray/Pillow not found — running headless (Ctrl-C to stop)")
        try:
            while True:
                time.sleep(60)
        except KeyboardInterrupt:
            gw.stop()
            print("\n[RPC] stopped")


if __name__ == "__main__":
    main()
