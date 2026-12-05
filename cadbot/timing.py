# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Where the time goes in one spoken turn, logged as one line:

    timing: whisper 1.9s · to Claude 0.0s · first reply 2.1s · speak 3.0s · voice 0.6s
            = 7.6s from end of speech to cadbot's voice

All times use time.monotonic(). Measures only; decides nothing.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class TurnTiming:
    heard_at: float | None = None
    """When the person stopped talking (the end of their speech was detected)."""
    stt_s: float = 0.0
    """How long Whisper took to turn that speech into words."""
    marks: dict[str, float] = field(default_factory=dict)

    def mark(self, name: str, at: float | None = None) -> None:
        """Record when `name` first happened in this turn (later repeats are ignored)."""
        self.marks.setdefault(name, time.monotonic() if at is None else at)

    def _gap(self, start: float | None, end: str) -> float | None:
        if start is None or end not in self.marks:
            return None
        return self.marks[end] - start

    def summary(self) -> str | None:
        """One line for the log, or None when this turn wasn't started by speech."""
        if self.heard_at is None:
            return None
        request = self.marks.get("request")
        parts = [f"whisper {self.stt_s:.1f}s"]
        steps = (
            ("to Claude", self.heard_at + self.stt_s, "request"),
            ("first reply", request, "first_event"),
            ("speak", request, "speak_call"),
            ("voice", self.marks.get("speak_call"), "voice"),
        )
        for label, start, end in steps:
            gap = self._gap(start, end)
            if gap is not None:
                parts.append(f"{label} {gap:.1f}s")
        total = self._gap(self.heard_at, "voice")
        tail = (f" = {total:.1f}s from end of speech to cadbot's voice" if total is not None
                else " (cadbot didn't speak)")
        return "timing: " + " · ".join(parts) + tail
