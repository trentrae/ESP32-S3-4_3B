"""The live link between one panel and Home Assistant.

Pushes state to the panel through its ESPHome actions, and turns the panel's
esphome.property_panel events into Home Assistant action calls.
docs/PROTOCOL.md is the contract.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError, ServiceNotFound
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_state_change_event

from . import mapping
from .const import (
    CLIMATE_SLOTS,
    CONF_ALARM,
    CONF_CLIMATES,
    CONF_DEVICE_ID,
    CONF_DOORS,
    CONF_FEELS,
    CONF_LIGHTS,
    CONF_LUX,
    CONF_NODE,
    CONF_OUTSIDE,
    CONF_PRESENCE,
    CONF_PROPANE,
    CONF_PROPANE_FULL,
    CONF_PROPANE_TEMP,
    CONF_PROPERTY,
    DEFAULTS,
    DOMAIN,
    DOOR_SLOTS,
    KIND_LOCK,
    LIGHT_SLOTS,
    PANEL_EVENT,
    PROTOCOL_VERSION,
)

_LOGGER = logging.getLogger(__name__)


def _snap(state: State | None) -> mapping.Snap | None:
    if state is None:
        return None
    return mapping.Snap(state.state, dict(state.attributes), state.last_changed.timestamp())


class PanelLink:
    """One configured panel."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.device_id: str = entry.data[CONF_DEVICE_ID]
        self._node: str | None = entry.data.get(CONF_NODE)
        self._unsubs: list[Callable[[], None]] = []
        self._light_slots: list[tuple[str, str] | None] = [None] * LIGHT_SLOTS
        self._watch: dict[str, list[tuple[str, int]]] = {}

    # ------------------------------------------------------------------ options

    @property
    def options(self) -> dict[str, Any]:
        return {**DEFAULTS, **self.entry.options}

    def _doors(self) -> list[dict[str, Any]]:
        return list(self.options.get(CONF_DOORS, []))[:DOOR_SLOTS]

    def _climates(self) -> list[dict[str, Any]]:
        return list(self.options.get(CONF_CLIMATES, []))[:CLIMATE_SLOTS]

    def _alarm(self) -> str | None:
        return self.options.get(CONF_ALARM) or None

    def _is_alarmo(self) -> bool:
        alarm = self._alarm()
        if not alarm:
            return False
        reg = er.async_get(self.hass).async_get(alarm)
        return reg is not None and reg.platform == "alarmo"

    def _assign_lights(self) -> None:
        chosen: list[tuple[str, str, bool]] = []
        for light in self.options.get(CONF_LIGHTS, []):
            state = self.hass.states.get(light["entity"])
            attrs = state.attributes if state else {}
            chosen.append(
                (light["entity"], light["name"], mapping.supports_brightness(light["entity"], attrs))
            )
        self._light_slots = mapping.assign_light_slots(chosen)

    # -------------------------------------------------------------- lifecycle

    async def async_start(self) -> None:
        self._assign_lights()
        self._build_watch()
        if self._watch:
            self._unsubs.append(
                async_track_state_change_event(self.hass, list(self._watch), self._on_state)
            )
        self._unsubs.append(self.hass.bus.async_listen(PANEL_EVENT, self._on_panel_event))
        if self._node is None:
            self._node = self._node_from_esphome()
        # The panel may already be connected and past its hello; push now if
        # its actions exist, otherwise the next hello will ask.
        if self._node and self._has_action("pp_config"):
            await self.async_push_all()

    async def async_stop(self) -> None:
        while self._unsubs:
            self._unsubs.pop()()

    def _build_watch(self) -> None:
        watch: dict[str, list[tuple[str, int]]] = {}

        def add(entity: str | None, kind: str, slot: int = 0) -> None:
            if entity:
                watch.setdefault(entity, []).append((kind, slot))

        for i, door in enumerate(self._doors()):
            add(door["entity"], "door", i)
            add(door.get("contact"), "door", i)
        for i, light in enumerate(self._light_slots):
            if light:
                add(light[0], "light", i)
        for i, zone in enumerate(self._climates()):
            add(zone["entity"], "climate", i)
        add(self._alarm(), "alarm")
        opts = self.options
        for key in (CONF_OUTSIDE, CONF_FEELS, CONF_LUX, CONF_PROPANE, CONF_PROPANE_TEMP):
            add(opts.get(key), "env")
        add(opts.get(CONF_PRESENCE), "presence")
        self._watch = watch

    # ------------------------------------------------------------ the device

    def _node_from_esphome(self) -> str | None:
        """The panel's node name, from the ESPHome entry that owns the device."""
        device = dr.async_get(self.hass).async_get(self.device_id)
        if device is None:
            return None
        for entry_id in device.config_entries:
            entry = self.hass.config_entries.async_get_entry(entry_id)
            if entry is None or entry.domain != "esphome":
                continue
            runtime = getattr(entry, "runtime_data", None)
            info = getattr(runtime, "device_info", None)
            name = getattr(info, "name", None) or entry.data.get("device_name")
            if name:
                return str(name)
        return None

    def _service(self, action: str) -> str:
        return f"{(self._node or '').replace('-', '_')}_{action}"

    def _has_action(self, action: str) -> bool:
        return bool(self._node) and self.hass.services.has_service("esphome", self._service(action))

    async def _send(self, action: str, data: dict[str, Any]) -> None:
        if not self._node:
            return
        try:
            await self.hass.services.async_call(
                "esphome", self._service(action), data, blocking=True
            )
        except ServiceNotFound:
            _LOGGER.debug("%s: panel not connected, %s not sent", self._node, action)
        except HomeAssistantError as err:
            _LOGGER.warning("%s: %s failed: %s", self._node, action, err)

    # ---------------------------------------------------------- pushes

    async def async_push_all(self) -> None:
        await self._push_config()
        for i in range(len(self._doors())):
            await self._push_door(i)
        for i, light in enumerate(self._light_slots):
            if light:
                await self._push_light(i)
        for i in range(len(self._climates())):
            await self._push_climate(i)
        await self._push_alarm()
        await self._push_env()

    async def _push_config(self) -> None:
        opts = self.options
        await self._send(
            "pp_config",
            mapping.config_payload(
                property_name=opts.get(CONF_PROPERTY) or self.entry.title,
                doors=self._doors(),
                light_slots=self._light_slots,
                climates=self._climates(),
                options=opts,
                has_propane=bool(opts.get(CONF_PROPANE)),
            ),
        )

    async def _push_door(self, slot: int) -> None:
        door = self._doors()[slot]
        contact = door.get("contact")
        await self._send(
            "pp_door",
            mapping.door_payload(
                slot,
                _snap(self.hass.states.get(door["entity"])),
                _snap(self.hass.states.get(contact)) if contact else None,
            ),
        )

    async def _push_light(self, slot: int) -> None:
        light = self._light_slots[slot]
        if light:
            await self._send(
                "pp_light", mapping.light_payload(slot, _snap(self.hass.states.get(light[0])))
            )

    async def _push_climate(self, slot: int) -> None:
        zone = self._climates()[slot]
        await self._send(
            "pp_climate", mapping.climate_payload(slot, _snap(self.hass.states.get(zone["entity"])))
        )

    async def _push_alarm(self) -> None:
        alarm = self._alarm()
        if not alarm:
            return
        state = self.hass.states.get(alarm)
        names: list[str] = []
        if state is not None:
            # Alarmo lists what tripped it; show names, not entity ids.
            for entity_id in state.attributes.get("open_sensors") or {}:
                sensor = self.hass.states.get(entity_id)
                names.append(sensor.name if sensor else entity_id)
        await self._send("pp_alarm", mapping.alarm_payload(_snap(state), names))

    async def _push_env(self) -> None:
        opts = self.options

        def snap(key: str) -> mapping.Snap | None:
            entity = opts.get(key)
            if not entity:
                return None
            return mapping.weather_as_temperature(_snap(self.hass.states.get(entity)), entity)

        await self._send(
            "pp_env",
            mapping.env_payload(
                outside=snap(CONF_OUTSIDE),
                feels=snap(CONF_FEELS),
                lux=snap(CONF_LUX),
                propane=snap(CONF_PROPANE),
                propane_temp=snap(CONF_PROPANE_TEMP),
                propane_full=float(opts.get(CONF_PROPANE_FULL, 0) or 0),
            ),
        )

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        entity_id = event.data["entity_id"]
        for kind, slot in self._watch.get(entity_id, []):
            if kind == "door":
                self.hass.async_create_task(self._push_door(slot))
            elif kind == "light":
                self.hass.async_create_task(self._push_light(slot))
            elif kind == "climate":
                self.hass.async_create_task(self._push_climate(slot))
            elif kind == "alarm":
                self.hass.async_create_task(self._push_alarm())
            elif kind == "env":
                self.hass.async_create_task(self._push_env())
            elif kind == "presence":
                new = event.data["new_state"]
                if new is not None and new.state == "on":
                    self.hass.async_create_task(self._send("pp_wake", {}))

    # ------------------------------------------------------------ events

    @callback
    def _on_panel_event(self, event: Event) -> None:
        if event.data.get("device_id") != self.device_id:
            return
        self.hass.async_create_task(self._handle(dict(event.data)))

    async def _handle(self, data: dict[str, Any]) -> None:
        action = data.get("action")
        if action == "hello":
            await self._hello(data)
            return

        call = self._call_for(action, data)
        if call is None:
            return
        _LOGGER.debug("panel %s -> %s.%s", action, call.domain, call.service)
        try:
            await self.hass.services.async_call(
                call.domain, call.service, call.data, blocking=False
            )
        except HomeAssistantError as err:
            _LOGGER.warning("panel %s: %s.%s failed: %s", action, call.domain, call.service, err)

    async def _hello(self, data: dict[str, Any]) -> None:
        # Remember the node name the panel reports; it is what its actions
        # are called, and it survives the ESPHome entry not being loaded yet.
        node = str(data.get("node") or "")
        if node:
            self._node = node
            if self.entry.data.get(CONF_NODE) != node:
                self.hass.config_entries.async_update_entry(
                    self.entry, data={**self.entry.data, CONF_NODE: node}
                )
        try:
            protocol = int(data.get("protocol", 0))
        except (TypeError, ValueError):
            protocol = 0
        issue_id = f"protocol_{self.entry.entry_id}"
        if protocol != PROTOCOL_VERSION:
            _LOGGER.warning(
                "%s speaks protocol %s, this integration speaks %s - update the one that is behind",
                node or self.device_id,
                protocol,
                PROTOCOL_VERSION,
            )
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.ERROR,
                translation_key="protocol_mismatch",
                translation_placeholders={
                    "panel": node or self.entry.title,
                    "panel_protocol": str(protocol),
                    "protocol": str(PROTOCOL_VERSION),
                },
            )
            return
        ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        await self.async_push_all()

    def _call_for(self, action: Any, data: dict[str, Any]) -> mapping.Call | None:
        def slot(limit: int) -> int | None:
            try:
                value = int(data.get("slot", -1))
            except (TypeError, ValueError):
                return None
            return value if 0 <= value < limit else None

        if action == "door":
            i = slot(DOOR_SLOTS)
            doors = self._doors()
            if i is None or i >= len(doors):
                return None
            return mapping.door_call(str(data.get("command", "")), doors[i]["entity"])

        if action == "lock_all":
            locks = [d["entity"] for d in self._doors() if mapping.door_kind(d["entity"]) == KIND_LOCK]
            return mapping.Call("lock", "lock", {"entity_id": locks}) if locks else None

        if action in ("light_toggle", "light_level"):
            i = slot(LIGHT_SLOTS)
            light = self._light_slots[i] if i is not None else None
            if light is None:
                return None
            if action == "light_toggle":
                return mapping.Call("homeassistant", "toggle", {"entity_id": light[0]})
            try:
                pct = max(0, min(100, int(float(data.get("value", "")))))
            except (TypeError, ValueError):
                return None
            return mapping.Call("light", "turn_on", {"entity_id": light[0], "brightness_pct": pct})

        if action == "lights_off":
            entities = [
                self._light_slots[i][0]
                for i in mapping.parse_slots(str(data.get("slots", "")), LIGHT_SLOTS)
                if self._light_slots[i]
            ]
            return (
                mapping.Call("homeassistant", "turn_off", {"entity_id": entities})
                if entities
                else None
            )

        if action in ("climate_target", "climate_mode"):
            i = slot(CLIMATE_SLOTS)
            zones = self._climates()
            if i is None or i >= len(zones):
                return None
            entity = zones[i]["entity"]
            value = str(data.get("value", ""))
            if action == "climate_mode":
                return mapping.Call("climate", "set_hvac_mode", {"entity_id": entity, "hvac_mode": value})
            try:
                return mapping.Call(
                    "climate", "set_temperature", {"entity_id": entity, "temperature": float(value)}
                )
            except ValueError:
                return None

        alarm = self._alarm()
        if action in ("arm", "disarm", "arm_now") and not alarm:
            _LOGGER.warning("panel asked to %s but no alarm is configured", action)
            return None
        if action == "arm":
            return mapping.arm_call(
                alarm, str(data.get("mode", "")), str(data.get("code", "")), alarmo=self._is_alarmo()
            )
        if action == "disarm":
            return mapping.disarm_call(alarm, str(data.get("code", "")))
        if action == "arm_now":
            call = mapping.arm_now_call(alarm, str(data.get("mode", "")), alarmo=self._is_alarmo())
            if call is None:
                _LOGGER.info("Arm now needs Alarmo; %s is not an Alarmo entity", alarm)
            return call

        _LOGGER.debug("ignoring unknown panel action %r", action)
        return None
