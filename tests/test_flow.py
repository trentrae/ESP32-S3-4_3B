"""Setup and Configure flows."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.property_panel.const import DOMAIN


def _panel_device(hass: HomeAssistant) -> str:
    """A device the way ESPHome registers a Property Panel."""
    esphome_entry = MockConfigEntry(domain="esphome", data={"device_name": "property-panel-abc123"})
    esphome_entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=esphome_entry.entry_id,
        connections={(dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:ff")},
        manufacturer="trentrae",
        model="property_panel",
        name="Property Panel abc123",
    )
    return device.id


async def test_no_panel_aborts(hass: HomeAssistant, esphome_loaded) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "no_panels"


async def test_full_setup(hass: HomeAssistant, esphome_loaded) -> None:
    device_id = _panel_device(hass)
    hass.states.async_set("lock.front", "locked", {"friendly_name": "Front Door Deadbolt"})
    hass.states.async_set("cover.garage", "closed", {"friendly_name": "Garage"})
    hass.states.async_set("light.kitchen", "off", {"friendly_name": "Kitchen", "supported_color_modes": ["brightness"]})
    hass.states.async_set("climate.down", "heat", {"friendly_name": "Downstairs"})

    flow = hass.config_entries.flow
    result = await flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["step_id"] == "user"

    result = await flow.async_configure(result["flow_id"], {"device_id": device_id})
    assert result["step_id"] == "general"
    result = await flow.async_configure(
        result["flow_id"],
        {"property_name": "Elk Ridge", "code_length": 6, "zone_count": 12,
         "exit_delay_stay": 30, "exit_delay_away": 60},
    )
    assert result["step_id"] == "doors"

    # Five doors do not fit.
    result = await flow.async_configure(
        result["flow_id"], {"doors": ["lock.front", "cover.garage", "lock.a", "lock.b", "lock.c"]}
    )
    assert result["errors"] == {"doors": "too_many_doors"}

    result = await flow.async_configure(result["flow_id"], {"doors": ["lock.front", "cover.garage"]})
    assert result["step_id"] == "door_details"
    # A lock offers a contact sensor; a cover does not.
    keys = {str(k) for k in result["data_schema"].schema}
    assert "door_1_contact" in keys and "door_2_contact" not in keys
    result = await flow.async_configure(
        result["flow_id"], {"door_1_name": "Front Door", "door_2_name": "Garage"}
    )
    assert result["step_id"] == "lights"

    result = await flow.async_configure(result["flow_id"], {"lights": ["light.kitchen"]})
    assert result["step_id"] == "light_names"
    result = await flow.async_configure(result["flow_id"], {"light_1_name": "Kitchen"})
    assert result["step_id"] == "climate"

    result = await flow.async_configure(result["flow_id"], {"climates": ["climate.down"]})
    assert result["step_id"] == "climate_names"
    result = await flow.async_configure(result["flow_id"], {"climate_1_name": "Downstairs"})
    assert result["step_id"] == "sensors"

    result = await flow.async_configure(result["flow_id"], {"propane_full": 12.5})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Elk Ridge"
    assert result["data"] == {"device_id": device_id}
    opts = result["options"]
    assert opts["doors"] == [
        {"entity": "lock.front", "name": "Front Door", "contact": None},
        {"entity": "cover.garage", "name": "Garage", "contact": None},
    ]
    assert opts["lights"] == [{"entity": "light.kitchen", "name": "Kitchen"}]
    assert opts["climates"] == [{"entity": "climate.down", "name": "Downstairs"}]
    assert opts["zone_count"] == 12

    # The same panel cannot be set up twice.
    again = await flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert again["type"] is FlowResultType.ABORT


async def test_options_menu_edits_and_saves(hass: HomeAssistant, esphome_loaded) -> None:
    device_id = _panel_device(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=device_id,
        data={"device_id": device_id},
        options={"property_name": "Elk Ridge", "doors": [], "lights": [], "climates": []},
        title="Elk Ridge",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.MENU
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "behaviour"})
    assert result["step_id"] == "behaviour"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"idle_return": 90, "sleep_after": 0, "sleep_backlight": False, "stale_after": 600,
         "climate_min": 60, "climate_max": 80, "propane_amber": 25, "propane_red": 10,
         "lux_day": 100, "lux_night": 20},
    )
    assert result["type"] is FlowResultType.MENU
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "save"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["sleep_after"] == 0
    assert entry.options["sleep_backlight"] is False
    assert entry.options["property_name"] == "Elk Ridge"
