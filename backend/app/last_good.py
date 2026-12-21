"""Last successful fetch per provider, kept across backend restarts.

Without it every restart shows empty cards until the first poll succeeds, and
while a provider is rate-limiting that takes several minutes.
"""

from __future__ import annotations

import logging
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from .models import ProviderUsage

logger = logging.getLogger(__name__)

_ADAPTER = TypeAdapter(list[ProviderUsage])


def load_last_good(path: Path) -> list[ProviderUsage]:
    try:
        return _ADAPTER.validate_json(path.read_bytes())
    except FileNotFoundError:
        return []
    except (OSError, ValidationError) as exc:
        # A broken cache only costs the bridge after a restart, never the start.
        logger.warning("last_good.unreadable %s: %s", path, exc.__class__.__name__)
        return []


def save_last_good(path: Path, items: list[ProviderUsage]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".tmp")
        temp.write_bytes(_ADAPTER.dump_json(items))
        temp.replace(path)
    except OSError as exc:
        logger.warning("last_good.unwritable %s: %s", path, exc.__class__.__name__)
