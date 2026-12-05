# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Pi folders: settings in <checkout>/.config, data and cache in the home folder."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from cadbot.platform.pi.paths import CHECKOUT, make_paths


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    root = tmp_path / "cadbot"
    root.mkdir()
    (root / "pyproject.toml").write_text("[project]\nname = 'cadbot'\n")
    return root


def test_settings_live_in_the_checkout(tmp_path: Path, checkout: Path,
                                       monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CADBOT_MODELS_DIR", raising=False)
    home = tmp_path / "home"
    paths = make_paths(home, checkout)
    assert paths.config_dir == checkout / ".config"
    assert paths.data_dir == home / "var" / "lib" / "cadbot"
    assert paths.cache_dir == home / "var" / "cache" / "cadbot"
    assert paths.models_dir == home / "var" / "lib" / "cadbot" / "models"


def test_not_a_checkout_falls_back_to_home_config(tmp_path: Path) -> None:
    home = tmp_path / "home"
    assert make_paths(home, tmp_path / "site-packages").config_dir == (
        home / ".config" / "cadbot")


def test_api_key_comes_from_the_settings_folder(tmp_path: Path, checkout: Path,
                                                monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    secrets = checkout / ".config" / "secrets.env"
    secrets.parent.mkdir()
    secrets.write_text("ANTHROPIC_API_KEY=test-not-a-real-key\n")
    assert make_paths(tmp_path / "home", checkout).get_secret(
        "ANTHROPIC_API_KEY") == "test-not-a-real-key"


def test_this_repo_is_found_and_its_settings_folder_is_git_ignored() -> None:
    assert (CHECKOUT / "pyproject.toml").is_file()
    for name in (".config/config.yaml", ".config/secrets.env"):
        result = subprocess.run(["git", "check-ignore", "-q", name], cwd=CHECKOUT,
                                check=False)
        assert result.returncode == 0, f"{name} must be ignored by git"
