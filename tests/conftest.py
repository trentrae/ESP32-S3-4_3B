"""Test setup for the Property Panel integration.

Run with pytest-homeassistant-custom-component installed:

    pip install pytest-homeassistant-custom-component
    pytest tests
"""

import pytest

pytest_plugins = ["pytest_homeassistant_custom_component"]


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    yield


@pytest.fixture
def esphome_loaded(hass):
    """Pretend the ESPHome integration is loaded.

    Property Panel depends on it, but the tests stand in for the panel with
    plain mocked services, so the real integration (and its network client)
    is not needed.
    """
    hass.config.components.add("esphome")
    return hass
