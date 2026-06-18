# CustomRPC Desktop

Custom Discord Rich Presence for **macOS** and **Linux** — runs in the system tray, starts at login, no Electron bloat.

Inspired by [CustomRPC for Android](https://github.com/khoirulaksara/CustomRPC).

---

## Features

- Activity types: Playing, Streaming, Listening, Watching, Competing
- Details, state, large/small images with tooltips
- Up to 2 buttons
- Elapsed timestamp
- User status: online / idle / dnd / invisible
- System tray icon on macOS (menu bar) and Linux
- Auto-reconnect on network drops
- Autostart on login (LaunchAgent on macOS, systemd on Linux)

---

## Requirements

- Python 3.9+
- pip

**macOS:** Python from [python.org](https://www.python.org/downloads/) or Homebrew (`brew install python`)  
**Linux:** `sudo apt install python3 python3-pip` (or equivalent)

---

## Setup

### 1. Clone

```bash
git clone https://github.com/PolarBearStan009/CustomRPC-Desktop
cd CustomRPC-Desktop
```

### 2. Install dependencies

```bash
pip3 install -r requirements.txt
```

> **Linux note:** If the tray icon doesn't appear, install the GTK backend:
> ```bash
> sudo apt install gir1.2-appindicator3-0.1   # Ubuntu/Debian
> # or
> sudo dnf install libappindicator-gtk3        # Fedora
> ```

### 3. Configure

```bash
cp config.json.example config.json
```

Edit `config.json`:

```json
{
  "token": "YOUR_DISCORD_USER_TOKEN_HERE",
  "status": "online",
  "activity": {
    "type": 0,
    "name": "something cool",
    "details": "having fun",
    "state": "vibing",
    "application_id": "",
    "large_image": "",
    "large_text": "",
    "small_image": "",
    "small_text": "",
    "timestamp_start": true,
    "stream_url": "",
    "button1_label": "",
    "button1_url": "",
    "button2_label": "",
    "button2_url": ""
  }
}
```

#### Getting your Discord user token

1. Open Discord in your **browser** (discord.com/app)
2. Open DevTools → **Console** tab (`F12`)
3. Paste this and hit Enter:

```js
window.webpackChunkdiscord_app.push([
  [Math.random()],
  {},
  req => {
    for (const m of Object.values(req.c)) {
      if (m?.exports?.default?.getToken)
        console.log(m.exports.default.getToken());
    }
  }
]);
```

4. Copy the token that appears

> **Keep your token private** — it gives full access to your account. Never share it.

#### Activity types

| Value | Type |
|-------|------|
| `0` | Playing |
| `1` | Streaming (requires `stream_url`) |
| `2` | Listening |
| `3` | Watching |
| `5` | Competing |

#### Images

For `large_image` / `small_image`:
- Use an **asset key** from a Discord application (create one at [discord.com/developers](https://discord.com/developers/applications) → Rich Presence → Art Assets), then set `application_id` to its Client ID
- Or use any image URL starting with `https://`

---

### 4. Run

```bash
python3 rpc.py
```

A tray icon will appear. Presence updates within a few seconds.

To run headless (no tray, e.g. SSH/server):

```bash
pip3 install websockets   # skip pystray/Pillow
python3 rpc.py
```

---

## Autostart at login

```bash
chmod +x autostart/install.sh
./autostart/install.sh
```

- **macOS**: installs a LaunchAgent in `~/Library/LaunchAgents/`
- **Linux**: installs a systemd user service

To uninstall autostart:

```bash
# macOS
launchctl unload ~/Library/LaunchAgents/com.customrpc.desktop.plist
rm ~/Library/LaunchAgents/com.customrpc.desktop.plist

# Linux
systemctl --user disable --now customrpc.service
rm ~/.config/systemd/user/customrpc.service
```

---

## Logs

```bash
# macOS
tail -f /tmp/customrpc.log

# Linux
journalctl --user -u customrpc -f
```

---

## Status values

`"status"` in config.json:

| Value | Appearance |
|-------|-----------|
| `"online"` | Green dot |
| `"idle"` | Yellow moon |
| `"dnd"` | Red minus |
| `"invisible"` | Grey (offline-looking) |

---

## Disclaimer

This uses a Discord user token to set presence via the gateway. This is a self-bot and technically against Discord's ToS. Use at your own risk — in practice it's widely used and has no known enforcement for personal presence tools.
