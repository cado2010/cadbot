# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Choosing which monitor shows the face (`face.screen`)."""

from __future__ import annotations

import pygame
import pytest

from cadbot.config import FaceConfig
from cadbot.platform.common.pygame_display import PygameDisplay, choose_screen

BIG, SMALL = (1920, 1080), (600, 1024)


def test_auto_full_screen_picks_the_small_screen_over_a_setup_monitor() -> None:
    assert choose_screen([BIG, SMALL], "auto", fullscreen=True) == 1
    assert choose_screen([SMALL, BIG], "auto", fullscreen=True) == 0


def test_auto_window_and_single_screen_use_the_first() -> None:
    assert choose_screen([BIG, SMALL], "auto", fullscreen=False) == 0
    assert choose_screen([SMALL], "auto", fullscreen=True) == 0
    assert choose_screen([], "auto", fullscreen=True) == 0


def test_a_number_picks_that_screen_and_falls_back_when_missing(
        caplog: pytest.LogCaptureFixture) -> None:
    assert choose_screen([BIG, SMALL], 0, fullscreen=True) == 0
    assert choose_screen([BIG, SMALL], 1, fullscreen=True) == 1
    assert choose_screen([BIG], 2, fullscreen=True) == 0
    assert "only 1 screen" in caplog.text


def test_config_accepts_auto_or_a_number() -> None:
    assert FaceConfig().screen == "auto"
    assert FaceConfig(screen=1).screen == 1
    with pytest.raises(ValueError):
        FaceConfig(screen="biggest")


def test_a_tap_is_not_counted_twice() -> None:
    """A touchscreen tap arrives as FINGERDOWN plus an emulated mouse click."""
    display = PygameDisplay(fullscreen=False, video_driver="dummy")
    display.open()
    try:
        pygame.event.clear()
        pygame.event.post(pygame.event.Event(pygame.FINGERDOWN, x=0.5, y=0.5, touch_id=1,
                                             finger_id=0, dx=0, dy=0, pressure=1))
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                             pos=(360, 640), touch=True))
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                             pos=(10, 10), touch=False))
        downs = [e for e in display.poll_events() if e.kind == "pointer_down"]
        assert [e.pos for e in downs] == [(360, 640), (10, 10)]
    finally:
        display.close()
