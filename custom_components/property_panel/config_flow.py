"""Config and options flow for Property Panel.

Setup: pick the panel, then walk through the house - alarm, doors, lights,
climate, sensors - choosing entities with Home Assistant's own pickers.
Configure (options): the same forms from a menu, plus the behaviour numbers.

Everything chosen is stored in the entry's options and pushed to the panel by
link.py; nothing about the house is compiled into the firmware.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import selector

from .const import (
    CLIMATE_SLOTS,
    CONF_ALARM,
    CONF_CLIMATE_MAX,
    CONF_CLIMATE_MIN,
    CONF_CLIMATES,
    CONF_CODE_LENGTH,
    CONF_DEVICE_ID,
    CONF_DOORS,
    CONF_EXIT_AWAY,
    CONF_EXIT_STAY,
    CONF_FEELS,
    CONF_IDLE_RETURN,
    CONF_LIGHTS,
    CONF_LUX,
    CONF_LUX_DAY,
    CONF_LUX_NIGHT,
    CONF_OUTSIDE,
    CONF_PRESENCE,
    CONF_PROPANE,
    CONF_PROPANE_AMBER,
    CONF_PROPANE_FULL,
    CONF_PROPANE_RED,
    CONF_PROPANE_TEMP,
    CONF_PROPERTY,
    CONF_SLEEP_AFTER,
    CONF_SLEEP_BACKLIGHT,
    CONF_STALE_AFTER,
    CONF_ZONE_COUNT,
    DEFAULTS,
    DOMAIN,
    DOOR_SLOTS,
    LIGHT_SLOTS,
    PROJECT_MANUFACTURER,
    PROJECT_MODEL,
)

ENTITY_KEYS_SENSORS = (CONF_OUTSIDE, CONF_FEELS, CONF_PROPANE, CONF_PROPANE_TEMP, CONF_LUX, CONF_PRESENCE)


def _num(minimum: float, maximum: float, step: float = 1, unit: str | None = None) -> selector.NumberSelector:
    config = selector.NumberSelectorConfig(
        min=minimum, max=maximum, step=step, mode=selector.NumberSelectorMode.BOX
    )
    if unit:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _entity(domain: str | list[str], multiple: bool = False) -> selector.EntitySelector:
    return selector.EntitySelector(selector.EntitySelectorConfig(domain=domain, multiple=multiple))


def _text() -> selector.TextSelector:
    return selector.TextSelector()


def _opt(key: str, current: Any) -> vol.Optional:
    """An optional field that shows the current value but can be cleared."""
    if current in (None, "", []):
        return vol.Optional(key)
    return vol.Optional(key, description={"suggested_value": current})


def _panel_devices(hass: HomeAssistant) -> list[dr.DeviceEntry]:
    return [
        device
        for device in dr.async_get(hass).devices.values()
        if device.manufacturer == PROJECT_MANUFACTURER and device.model == PROJECT_MODEL
    ]


class _HouseSteps:
    """The house-mapping forms, shared by setup and Configure.

    Subclasses provide `hass`, `async_show_form` and `_after(step)`, which
    decides where each form leads.
    """

    hass: HomeAssistant
    _opts: dict[str, Any]
    _pending: list[str]

    def _name_of(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        return state.name if state else entity_id.split(".", 1)[-1].replace("_", " ").title()

    def _get(self, key: str) -> Any:
        return self._opts.get(key, DEFAULTS.get(key))

    # --- general ----------------------------------------------------------

    async def async_step_general(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._opts[CONF_PROPERTY] = user_input[CONF_PROPERTY].strip()
            self._opts[CONF_ALARM] = user_input.get(CONF_ALARM) or None
            for key in (CONF_CODE_LENGTH, CONF_ZONE_COUNT, CONF_EXIT_STAY, CONF_EXIT_AWAY):
                self._opts[key] = int(user_input[key])
            return await self._after("general")
        schema = vol.Schema(
            {
                vol.Required(CONF_PROPERTY, default=self._opts.get(CONF_PROPERTY) or self.hass.config.location_name): _text(),
                _opt(CONF_ALARM, self._opts.get(CONF_ALARM)): _entity("alarm_control_panel"),
                vol.Required(CONF_CODE_LENGTH, default=self._get(CONF_CODE_LENGTH)): _num(4, 8),
                vol.Required(CONF_ZONE_COUNT, default=self._get(CONF_ZONE_COUNT)): _num(0, 99),
                vol.Required(CONF_EXIT_STAY, default=self._get(CONF_EXIT_STAY)): _num(0, 600, unit="s"),
                vol.Required(CONF_EXIT_AWAY, default=self._get(CONF_EXIT_AWAY)): _num(0, 600, unit="s"),
            }
        )
        return self.async_show_form(step_id="general", data_schema=schema)

    # --- doors ------------------------------------------------------------

    async def async_step_doors(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = [d["entity"] for d in self._opts.get(CONF_DOORS, [])]
        if user_input is not None:
            chosen = list(user_input.get(CONF_DOORS) or [])
            if len(chosen) > DOOR_SLOTS:
                errors[CONF_DOORS] = "too_many_doors"
            else:
                self._pending = chosen
                if chosen:
                    return await self.async_step_door_details()
                self._opts[CONF_DOORS] = []
                return await self._after("doors")
            current = chosen
        schema = vol.Schema({_opt(CONF_DOORS, current): _entity(["lock", "cover", "binary_sensor"], multiple=True)})
        return self.async_show_form(step_id="doors", data_schema=schema, errors=errors)

    async def async_step_door_details(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        previous = {d["entity"]: d for d in self._opts.get(CONF_DOORS, [])}
        if user_input is not None:
            doors = []
            for i, entity in enumerate(self._pending, start=1):
                door = {"entity": entity, "name": user_input.get(f"door_{i}_name") or self._name_of(entity)}
                contact = user_input.get(f"door_{i}_contact")
                door["contact"] = contact or None
                doors.append(door)
            self._opts[CONF_DOORS] = doors
            return await self._after("doors")
        fields: dict[Any, Any] = {}
        lines = []
        for i, entity in enumerate(self._pending, start=1):
            old = previous.get(entity, {})
            fields[vol.Required(f"door_{i}_name", default=old.get("name") or self._name_of(entity))] = _text()
            # A lock knows whether it is thrown, not whether the door is open.
            # Covers and contacts are their own contact.
            if entity.startswith("lock."):
                fields[_opt(f"door_{i}_contact", old.get("contact"))] = _entity("binary_sensor")
            lines.append(f"{i}. {self._name_of(entity)} ({entity})")
        return self.async_show_form(
            step_id="door_details",
            data_schema=vol.Schema(fields),
            description_placeholders={"doors": "\n".join(lines)},
        )

    # --- lights -----------------------------------------------------------

    async def async_step_lights(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = [d["entity"] for d in self._opts.get(CONF_LIGHTS, [])]
        if user_input is not None:
            chosen = list(user_input.get(CONF_LIGHTS) or [])
            if len(chosen) > LIGHT_SLOTS:
                errors[CONF_LIGHTS] = "too_many_lights"
            else:
                self._pending = chosen
                if chosen:
                    return await self.async_step_light_names()
                self._opts[CONF_LIGHTS] = []
                return await self._after("lights")
            current = chosen
        schema = vol.Schema({_opt(CONF_LIGHTS, current): _entity(["light", "switch"], multiple=True)})
        return self.async_show_form(step_id="lights", data_schema=schema, errors=errors)

    async def async_step_light_names(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        previous = {d["entity"]: d for d in self._opts.get(CONF_LIGHTS, [])}
        if user_input is not None:
            self._opts[CONF_LIGHTS] = [
                {"entity": e, "name": user_input.get(f"light_{i}_name") or self._name_of(e)}
                for i, e in enumerate(self._pending, start=1)
            ]
            return await self._after("lights")
        fields = {
            vol.Required(f"light_{i}_name", default=previous.get(e, {}).get("name") or self._name_of(e)): _text()
            for i, e in enumerate(self._pending, start=1)
        }
        lines = [f"{i}. {self._name_of(e)} ({e})" for i, e in enumerate(self._pending, start=1)]
        return self.async_show_form(
            step_id="light_names",
            data_schema=vol.Schema(fields),
            description_placeholders={"lights": "\n".join(lines)},
        )

    # --- climate ----------------------------------------------------------

    async def async_step_climate(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = [d["entity"] for d in self._opts.get(CONF_CLIMATES, [])]
        if user_input is not None:
            chosen = list(user_input.get(CONF_CLIMATES) or [])
            if len(chosen) > CLIMATE_SLOTS:
                errors[CONF_CLIMATES] = "too_many_zones"
            else:
                self._pending = chosen
                if chosen:
                    return await self.async_step_climate_names()
                self._opts[CONF_CLIMATES] = []
                return await self._after("climate")
            current = chosen
        schema = vol.Schema({_opt(CONF_CLIMATES, current): _entity("climate", multiple=True)})
        return self.async_show_form(step_id="climate", data_schema=schema, errors=errors)

    async def async_step_climate_names(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        previous = {d["entity"]: d for d in self._opts.get(CONF_CLIMATES, [])}
        if user_input is not None:
            self._opts[CONF_CLIMATES] = [
                {"entity": e, "name": user_input.get(f"climate_{i}_name") or self._name_of(e)}
                for i, e in enumerate(self._pending, start=1)
            ]
            return await self._after("climate")
        fields = {
            vol.Required(f"climate_{i}_name", default=previous.get(e, {}).get("name") or self._name_of(e)): _text()
            for i, e in enumerate(self._pending, start=1)
        }
        lines = [f"{i}. {self._name_of(e)} ({e})" for i, e in enumerate(self._pending, start=1)]
        return self.async_show_form(
            step_id="climate_names",
            data_schema=vol.Schema(fields),
            description_placeholders={"zones": "\n".join(lines)},
        )

    # --- sensors ----------------------------------------------------------

    async def async_step_sensors(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            for key in ENTITY_KEYS_SENSORS:
                self._opts[key] = user_input.get(key) or None
            self._opts[CONF_PROPANE_FULL] = float(user_input.get(CONF_PROPANE_FULL, DEFAULTS[CONF_PROPANE_FULL]))
            return await self._after("sensors")
        schema = vol.Schema(
            {
                _opt(CONF_OUTSIDE, self._opts.get(CONF_OUTSIDE)): _entity(["sensor", "weather"]),
                _opt(CONF_FEELS, self._opts.get(CONF_FEELS)): _entity("sensor"),
                _opt(CONF_PROPANE, self._opts.get(CONF_PROPANE)): _entity("sensor"),
                vol.Required(CONF_PROPANE_FULL, default=self._get(CONF_PROPANE_FULL)): _num(0.1, 200, 0.1),
                _opt(CONF_PROPANE_TEMP, self._opts.get(CONF_PROPANE_TEMP)): _entity("sensor"),
                _opt(CONF_LUX, self._opts.get(CONF_LUX)): _entity("sensor"),
                _opt(CONF_PRESENCE, self._opts.get(CONF_PRESENCE)): _entity("binary_sensor"),
            }
        )
        return self.async_show_form(step_id="sensors", data_schema=schema)

    # --- behaviour --------------------------------------------------------

    async def async_step_behaviour(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        int_keys = (
            CONF_IDLE_RETURN, CONF_SLEEP_AFTER, CONF_STALE_AFTER, CONF_CLIMATE_MIN, CONF_CLIMATE_MAX,
            CONF_PROPANE_AMBER, CONF_PROPANE_RED, CONF_LUX_DAY, CONF_LUX_NIGHT,
        )
        if user_input is not None:
            for key in int_keys:
                self._opts[key] = int(user_input[key])
            self._opts[CONF_SLEEP_BACKLIGHT] = bool(user_input[CONF_SLEEP_BACKLIGHT])
            return await self._after("behaviour")
        schema = vol.Schema(
            {
                vol.Required(CONF_IDLE_RETURN, default=self._get(CONF_IDLE_RETURN)): _num(10, 3600, unit="s"),
                vol.Required(CONF_SLEEP_AFTER, default=self._get(CONF_SLEEP_AFTER)): _num(0, 7200, unit="s"),
                vol.Required(CONF_SLEEP_BACKLIGHT, default=self._get(CONF_SLEEP_BACKLIGHT)): selector.BooleanSelector(),
                vol.Required(CONF_STALE_AFTER, default=self._get(CONF_STALE_AFTER)): _num(30, 7200, unit="s"),
                vol.Required(CONF_CLIMATE_MIN, default=self._get(CONF_CLIMATE_MIN)): _num(0, 120),
                vol.Required(CONF_CLIMATE_MAX, default=self._get(CONF_CLIMATE_MAX)): _num(0, 120),
                vol.Required(CONF_PROPANE_AMBER, default=self._get(CONF_PROPANE_AMBER)): _num(0, 100, unit="%"),
                vol.Required(CONF_PROPANE_RED, default=self._get(CONF_PROPANE_RED)): _num(0, 100, unit="%"),
                vol.Required(CONF_LUX_DAY, default=self._get(CONF_LUX_DAY)): _num(0, 100000, unit="lx"),
                vol.Required(CONF_LUX_NIGHT, default=self._get(CONF_LUX_NIGHT)): _num(0, 100000, unit="lx"),
            }
        )
        return self.async_show_form(step_id="behaviour", data_schema=schema)

    async def _after(self, step: str) -> ConfigFlowResult:  # pragma: no cover - overridden
        raise NotImplementedError


class PropertyPanelConfigFlow(_HouseSteps, ConfigFlow, domain=DOMAIN):
    """Set up a panel."""

    VERSION = 1

    def __init__(self) -> None:
        self._opts: dict[str, Any] = {}
        self._pending: list[str] = []
        self._device_id: str | None = None

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return PropertyPanelOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        panels = _panel_devices(self.hass)
        configured = {e.data.get(CONF_DEVICE_ID) for e in self._async_current_entries()}
        if not [d for d in panels if d.id not in configured]:
            return self.async_abort(reason="no_panels")
        if user_input is not None:
            self._device_id = user_input[CONF_DEVICE_ID]
            await self.async_set_unique_id(self._device_id)
            self._abort_if_unique_id_configured()
            return await self.async_step_general()
        schema = vol.Schema(
            {
                vol.Required(CONF_DEVICE_ID): selector.DeviceSelector(
                    selector.DeviceSelectorConfig(
                        filter=selector.DeviceFilterSelectorConfig(
                            integration="esphome", manufacturer=PROJECT_MANUFACTURER, model=PROJECT_MODEL
                        )
                    )
                )
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def _after(self, step: str) -> ConfigFlowResult:
        order = ["general", "doors", "lights", "climate", "sensors"]
        nxt = order.index(step) + 1
        if nxt < len(order):
            return await getattr(self, f"async_step_{order[nxt]}")()
        # Behaviour keeps its defaults on first setup; it is under Configure.
        return self.async_create_entry(
            title=self._opts.get(CONF_PROPERTY) or "Property Panel",
            data={CONF_DEVICE_ID: self._device_id},
            options=self._opts,
        )


class PropertyPanelOptionsFlow(_HouseSteps, OptionsFlow):
    """Change what a panel shows."""

    def __init__(self) -> None:
        self._opts: dict[str, Any] = {}
        self._pending: list[str] = []
        self._loaded = False

    def _load(self) -> None:
        if not self._loaded:
            self._opts = dict(self.config_entry.options)
            self._loaded = True

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        self._load()
        return self.async_show_menu(
            step_id="init",
            menu_options=["general", "doors", "lights", "climate", "sensors", "behaviour", "save"],
        )

    async def async_step_save(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_create_entry(data=self._opts)

    async def _after(self, step: str) -> ConfigFlowResult:
        return await self.async_step_init()
