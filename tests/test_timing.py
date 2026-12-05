# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""The per-turn timing log line: Whisper, Claude and Piper, from end of speech to voice."""

from __future__ import annotations

import dataclasses
import logging
import time

import pytest

from cadbot.timing import TurnTiming
from tests.fakes.claude import reply, tool_use
from tests.fakes.harness import make_harness, utterance


def test_summary_breaks_the_turn_into_stages() -> None:
    t = TurnTiming(heard_at=100.0, stt_s=1.9)
    t.mark("request", 101.9)
    t.mark("first_event", 104.0)
    t.mark("first_event", 109.0)  # only the first one counts
    t.mark("speak_call", 104.9)
    t.mark("voice", 105.5)
    line = t.summary()
    assert line == ("timing: whisper 1.9s · to Claude 0.0s · first reply 2.1s · speak 3.0s"
                    " · voice 0.6s = 5.5s from end of speech to cadbot's voice")


def test_no_summary_for_turns_not_started_by_speech() -> None:
    assert TurnTiming().summary() is None


def test_summary_when_cadbot_did_not_speak() -> None:
    t = TurnTiming(heard_at=10.0, stt_s=0.5)
    t.mark("request", 10.5)
    t.mark("first_event", 11.0)
    assert t.summary().endswith("(cadbot didn't speak)")  # type: ignore[union-attr]


async def test_a_spoken_turn_logs_its_timing(caplog: pytest.LogCaptureFixture) -> None:
    h = make_harness()
    h.client.script = [reply(tool_use("speak", text="Hello there.")), reply()]
    event = dataclasses.replace(utterance("hi"), heard_at=time.monotonic(), stt_s=0.4)
    with caplog.at_level(logging.INFO, logger="cadbot.agent.loop"):
        await h.agent.handle(event)
    lines = [r.getMessage() for r in caplog.records if r.getMessage().startswith("timing:")]
    assert len(lines) == 1
    assert "whisper 0.4s" in lines[0] and "from end of speech to cadbot's voice" in lines[0]
