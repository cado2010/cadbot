# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 cadbot contributors
"""Pi folders, all in the home folder of the user cadbot runs as (no sudo needed):
~/etc/cadbot (config.yaml and secrets.env), ~/var/lib/cadbot (data, models, logs),
~/var/cache/cadbot (cache).

UNTESTED: written before the Raspberry Pi hardware arrived.
"""

from __future__ import annotations

from pathlib import Path

from cadbot.platform.common.paths import DirPaths


def make_paths(home: Path | None = None) -> DirPaths:
    home = home or Path.home()
    config_dir = home / "etc" / "cadbot"
    return DirPaths(
        data_dir=home / "var" / "lib" / "cadbot",
        config_dir=config_dir,
        cache_dir=home / "var" / "cache" / "cadbot",
        secrets_file=config_dir / "secrets.env",
        use_keyring=False,
    )
