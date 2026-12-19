"""
Entry point. Composes the reference-architecture modules:

    7.1 input -> 7.2 detection -> 7.3 logging -> 7.4 communication
                                              -> 7.5 notification
"""
from __future__ import annotations

import logging as pylog
import sys
from pathlib import Path

from src.config.loader import load_config
from src.hal import is_mock


def main() -> int:
    cfg = load_config()
    pylog.basicConfig(
        level=pylog.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    pylog.info(
        "AmbientSense starting (name=%s, rpi_id=%s, config=%s, mock=%s)",
        cfg.system.name, cfg.system.rpi_id, cfg.path, is_mock(),
    )

    # TODO (next steps):
    #   - build sensors     (module 7.1)  using src.input.*
    #   - build detectors   (module 7.2)  using src.detection.*
    #   - wire logger, comm, notifier
    #   - run the main loop

    return 0


if __name__ == "__main__":
    sys.exit(main())