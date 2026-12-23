"""AmbientSense entry point — vertical slice B5.

Orchestrates the layers; contains no domain logic besides exception
handling (as requested by the course pattern).
"""
import logging as pylog
import os
import sys
import time

from src.config.loader import load_config
from src.detection.b5_typing import B5TypingDetector
from src.input.b5_sensors import B5SensorGroup

log = pylog.getLogger("ambientsense")


def main() -> int:
    pylog.basicConfig(
        level=pylog.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    try:
        config = load_config()
    except Exception:
        log.exception("Failed to load configuration")
        return 1

    try:
        sensors = B5SensorGroup(config)
        detector = B5TypingDetector(config.events["b5_typing"].params)
    except Exception:
        log.exception("Failed to initialize components")
        return 1

    window_s = float(config.events["b5_typing"].params["window_s"])
    max_windows = int(os.environ.get("AMBIENTSENSE_MAX_WINDOWS", "1"))

    try:
        for i in range(max_windows):
            accel, mic = sensors.collect_window(window_s)
            event = detector.evaluate(accel, mic, end_ts=time.monotonic())
            if event is not None:
                log.info("Event detected: %s features=%s",
                         event.type, event.features)
            else:
                log.info("Window %d: no event", i + 1)
    except KeyboardInterrupt:
        log.info("Interrupted by user")
    except Exception:
        log.exception("Runtime error")
        return 1
    finally:
        try:
            sensors.cleanup()
        except Exception:
            log.exception("Cleanup failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())