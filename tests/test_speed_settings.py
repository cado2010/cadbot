# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Settings that make cadbot answer faster on the Pi: the Whisper model and keep-alive."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from pydantic import ValidationError

from cadbot.agent.client import KEEPALIVE_S, AnthropicClient
from cadbot.config import SttConfig, load_config
from cadbot.models import whisper_dir
from cadbot.models.manifest import MANIFEST

REPO = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("model", ["small.en", "base.en", "tiny.en"])
def test_each_whisper_model_is_downloadable_and_found(model: str, tmp_path: Path) -> None:
    assert whisper_dir(tmp_path, model) == tmp_path / "whisper" / model
    files = {e.dest.rsplit("/", 1)[1] for e in MANIFEST if e.dest.startswith(f"whisper/{model}/")}
    assert files == {"config.json", "model.bin", "tokenizer.json", "vocabulary.txt"}


def test_unknown_whisper_model_is_rejected() -> None:
    with pytest.raises(ValidationError):
        SttConfig(model="medium.en")  # type: ignore[arg-type]


def test_example_config_uses_base_en_on_the_pi_only() -> None:
    example = REPO / "config.example.yaml"
    assert load_config("pi", path=example).stt.model == "base.en"
    assert load_config("windows", path=example).stt.model == "small.en"


def test_the_api_connection_is_kept_open_between_turns() -> None:
    client = AnthropicClient("test-not-a-real-key", 60)
    try:
        pool = client._client._client._transport._pool  # type: ignore[attr-defined]
        assert pool._keepalive_expiry == KEEPALIVE_S >= 60
    finally:
        asyncio.run(client.close())
