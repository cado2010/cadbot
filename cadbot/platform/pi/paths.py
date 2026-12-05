# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Pi folders, all owned by the user cadbot runs as (no sudo needed).

- Settings and secrets: `.config/` inside the cadbot checkout (e.g. ~/cadbot/.config/
  config.yaml and secrets.env), so they live with the code. Git ignores the folder.
- Data (people database, models, logs): ~/var/lib/cadbot. Cache: ~/var/cache/cadbot.
  Kept outside the checkout so a fresh clone or `git clean` can't delete them.

UNTESTED: written before the Raspberry Pi hardware arrived.
"""

from __future__ import annotations

from pathlib import Path

from cadbot.platform.common.paths import DirPaths

CHECKOUT = Path(__file__).resolve().parents[3]
"""The cadbot folder this code runs from (cadbot/platform/pi/paths.py → 3 levels up)."""


def settings_dir(checkout: Path = CHECKOUT, home: Path | None = None) -> Path:
    """<checkout>/.config; ~/.config/cadbot if cadbot isn't running from a checkout."""
    if (checkout / "pyproject.toml").is_file():
        return checkout / ".config"
    return (home or Path.home()) / ".config" / "cadbot"


def make_paths(home: Path | None = None, checkout: Path = CHECKOUT) -> DirPaths:
    home = home or Path.home()
    config_dir = settings_dir(checkout, home)
    return DirPaths(
        data_dir=home / "var" / "lib" / "cadbot",
        config_dir=config_dir,
        cache_dir=home / "var" / "cache" / "cadbot",
        secrets_file=config_dir / "secrets.env",
        use_keyring=False,
    )
