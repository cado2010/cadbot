#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
#
# Start cadbot on the Raspberry Pi, from SSH or a terminal on the Pi itself.
#
#   scripts/run-pi.sh            # run with transcripts and timing in the log (-v)
#   scripts/run-pi.sh --quiet    # run without -v
#   scripts/run-pi.sh <args>     # anything else is passed to `python -m cadbot`
#
# Sets what an SSH session lacks so cadbot reaches the desktop's screen and sound
# (WAYLAND_DISPLAY, XDG_RUNTIME_DIR), and saves each run's output to
# ~/var/lib/cadbot/logs/run-<date>-<time>.log. Ctrl+C stops cadbot.

set -euo pipefail

cd "$(dirname "$(readlink -f "$0")")/.."   # the cadbot folder, wherever this is run from
export PATH="$HOME/.local/bin:$PATH"       # where the uv installer puts uv

# Screen and sound: the desktop session's Wayland display and PipeWire live here.
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
if [[ -z "${WAYLAND_DISPLAY:-}" && -S "$XDG_RUNTIME_DIR/wayland-0" ]]; then
    export WAYLAND_DISPLAY=wayland-0
fi
if [[ -z "${WAYLAND_DISPLAY:-}" && -z "${DISPLAY:-}" ]]; then
    echo "warning: no desktop session found ($XDG_RUNTIME_DIR/wayland-0 is missing)." >&2
    echo "         cadbot will try to draw straight to the screen (kmsdrm), without the" >&2
    echo "         desktop's portrait rotation. Reboot to bring the desktop back." >&2
fi

if ! command -v uv >/dev/null; then
    echo "error: uv not found. Install it: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
    exit 1
fi

args=(-v)
if [[ "${1:-}" == "--quiet" ]]; then
    args=()
    shift
fi

log_dir="$HOME/var/lib/cadbot/logs"
mkdir -p "$log_dir"
log="$log_dir/run-$(date +%Y%m%d-%H%M%S).log"
echo "cadbot: starting (display ${WAYLAND_DISPLAY:-${DISPLAY:-kmsdrm}}); log: $log"

uv run python -m cadbot "${args[@]}" "$@" 2>&1 | tee "$log"
