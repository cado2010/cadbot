# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Pi display: full screen on the 5-inch screen, used in portrait.

Either the Touch Display 2 (DSI, natively portrait 720x1280) or an HDMI screen with USB
touch, such as the 5inch LCD Display-D (1024x600), turned to portrait in the desktop's
Screen Configuration. With a big setup monitor also connected, `face.screen: auto` picks
the smallest screen. kmsdrm when there is no desktop session.

UNTESTED: written before the Raspberry Pi hardware arrived. Verify with `pytest -m hardware`.
"""

from __future__ import annotations

import os

from cadbot.platform.base import ScreenChoice
from cadbot.platform.common.pygame_display import PygameDisplay


def make_display(_window_size: tuple[int, int] | None = None,
                 screen: ScreenChoice = "auto") -> PygameDisplay:
    has_desktop = bool(os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY"))
    return PygameDisplay(fullscreen=True, video_driver=None if has_desktop else "kmsdrm",
                         hide_cursor=True, screen=screen)
