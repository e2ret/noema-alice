"""Текстовые настройки моста: слова-триггеры вызова ИИ."""
from __future__ import annotations

import aiohttp

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_DEVICE_ID, CONF_SERVER, DOMAIN
from .coordinator import NoemaAliceCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: NoemaAliceCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        LlmPrefixesText(coordinator, entry.data[CONF_SERVER], entry.data[CONF_DEVICE_ID]),
    ])


class LlmPrefixesText(CoordinatorEntity[NoemaAliceCoordinator], TextEntity):
    _attr_has_entity_name = True
    _attr_name = "Слова вызова ИИ"
    _attr_native_max = 200

    def __init__(self, coordinator: NoemaAliceCoordinator, server: str, device_id: str) -> None:
        super().__init__(coordinator)
        self._server = server.rstrip("/")
        self._attr_unique_id = f"noema_alice_{device_id}_llm_prefixes"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, device_id)})

    @property
    def native_value(self) -> str | None:
        return (self.coordinator.data or {}).get("llm_prefixes")

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    async def async_set_value(self, value: str) -> None:
        s = async_get_clientsession(self.hass)
        async with s.post(
            f"{self._server}/_config",
            json={"llm_prefixes": value.strip()},
            timeout=aiohttp.ClientTimeout(total=10),
        ) as r:
            r.raise_for_status()
        await self.coordinator.async_request_refresh()
