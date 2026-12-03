"""Property Panel - configure an ESPHome security panel from Home Assistant.

One firmware runs at every property; this integration tells each panel which
doors, lights, zones and sensors it has, keeps it up to date, and carries out
what is tapped on it. See docs/PROTOCOL.md in the repository.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .link import PanelLink

type PropertyPanelConfigEntry = ConfigEntry[PanelLink]


async def async_setup_entry(hass: HomeAssistant, entry: PropertyPanelConfigEntry) -> bool:
    link = PanelLink(hass, entry)
    entry.runtime_data = link
    await link.async_start()
    options_seen = dict(entry.options)

    async def _updated(hass: HomeAssistant, entry: PropertyPanelConfigEntry) -> None:
        # The link also writes to entry.data (the node name it learns from the
        # panel's hello); only a change of options means a new house layout.
        nonlocal options_seen
        if dict(entry.options) != options_seen:
            options_seen = dict(entry.options)
            await hass.config_entries.async_reload(entry.entry_id)

    entry.async_on_unload(entry.add_update_listener(_updated))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PropertyPanelConfigEntry) -> bool:
    await entry.runtime_data.async_stop()
    return True
