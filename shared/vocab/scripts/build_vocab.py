#!/usr/bin/env python3
"""Compatibility entrypoint for building the local JLPT vocabulary data."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.vocab.scripts.vocab import core as _core


if __name__ == "__main__":
    raise SystemExit(_core.main())

sys.modules[__name__] = _core
