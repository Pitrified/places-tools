"""Test that the environment variables required by the test suite are set.

These are stubbed in ``tests/conftest.py`` and consumed by the params
classes during their ``_load_common_params`` call.
"""

import os


def test_google_maps_api_key_set() -> None:
    """``GOOGLE_MAPS_API_KEY`` is set by the root conftest."""
    assert "GOOGLE_MAPS_API_KEY" in os.environ
    assert os.environ["GOOGLE_MAPS_API_KEY"]


def test_sample_api_key_set() -> None:
    """``SAMPLE_API_KEY`` is set by the root conftest."""
    assert "SAMPLE_API_KEY" in os.environ
    assert os.environ["SAMPLE_API_KEY"]
