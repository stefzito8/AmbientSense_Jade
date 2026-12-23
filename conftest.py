"""Pytest bootstrap. Only resets mock state between tests: the HAL does
the try/except fallback at import time, so no sys.modules patching is
needed anymore.
"""
import pytest
from mocks import reset as _reset_mocks


@pytest.fixture(autouse=True)
def _reset_mock_state():
    _reset_mocks()
    yield
    _reset_mocks()