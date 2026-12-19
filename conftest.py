"""
Pytest bootstrap — installs the mocks before any `src` import, so
`import RPi.GPIO` and `import smbus2` inside drivers resolve to the
mock backends on PC.
"""
import os

# Force mock mode for the entire test suite unless already overridden.
os.environ.setdefault("AMBIENTSENSE_MOCK", "1")

from mocks import install, reset as reset_mocks  # noqa: E402

install()

import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_mocks():
    reset_mocks()
    yield
    reset_mocks()