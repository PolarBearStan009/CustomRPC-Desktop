#!/usr/bin/env bash
# Install CustomRPC Desktop autostart
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="$(command -v python3)"
RPC_PY="$SCRIPT_DIR/rpc.py"

if [[ "$(uname)" == "Darwin" ]]; then
    PLIST="$HOME/Library/LaunchAgents/com.customrpc.desktop.plist"
    cp "$SCRIPT_DIR/autostart/com.customrpc.desktop.plist" "$PLIST"
    sed -i '' "s|PYTHON_PATH|$PYTHON|g" "$PLIST"
    sed -i '' "s|RPC_PY_PATH|$RPC_PY|g" "$PLIST"
    launchctl load "$PLIST"
    echo "LaunchAgent installed — CustomRPC will start at login"

elif [[ "$(uname)" == "Linux" ]]; then
    SERVICE_DIR="$HOME/.config/systemd/user"
    mkdir -p "$SERVICE_DIR"
    SERVICE="$SERVICE_DIR/customrpc.service"
    cp "$SCRIPT_DIR/autostart/customrpc.service" "$SERVICE"
    sed -i "s|RPC_PY_PATH|$PYTHON $RPC_PY|g" "$SERVICE"
    systemctl --user daemon-reload
    systemctl --user enable --now customrpc.service
    echo "systemd user service installed — CustomRPC will start at login"
    echo "Logs: journalctl --user -u customrpc -f"

else
    echo "Unsupported OS: $(uname)"
    exit 1
fi
