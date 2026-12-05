# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""The Pi keeps everything in the user's home folder: ~/etc/cadbot, ~/var/lib/cadbot..."""

from __future__ import annotations

from pathlib import Path

import pytest

from cadbot.platform.pi.paths import make_paths


def test_folders_are_under_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CADBOT_MODELS_DIR", raising=False)
    paths = make_paths(tmp_path)
    assert paths.config_dir == tmp_path / "etc" / "cadbot"
    assert paths.data_dir == tmp_path / "var" / "lib" / "cadbot"
    assert paths.cache_dir == tmp_path / "var" / "cache" / "cadbot"
    assert paths.models_dir == tmp_path / "var" / "lib" / "cadbot" / "models"


def test_api_key_comes_from_home_secrets_file(tmp_path: Path,
                                              monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    secrets = tmp_path / "etc" / "cadbot" / "secrets.env"
    secrets.parent.mkdir(parents=True)
    secrets.write_text("ANTHROPIC_API_KEY=test-not-a-real-key\n")
    assert make_paths(tmp_path).get_secret("ANTHROPIC_API_KEY") == "test-not-a-real-key"
