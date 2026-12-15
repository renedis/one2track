import asyncio
from requests import ConnectTimeout, HTTPError
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from datetime import timedelta
from .client import get_client, One2TrackConfig
from .common import (
    CONF_USER_NAME,
    CONF_PASSWORD,
    CONF_ID,
    DOMAIN,
    LOGGER,
    DEFAULT_UPDATE_RATE_SEC
)

PLATFORMS = ["device_tracker", "sensor", "button"]

class GpsCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, api_client, config_entry=None):
        super().__init__(
            hass,
            LOGGER,
            config_entry=config_entry,
            name="One2Track Coordinator",
            update_interval=timedelta(seconds=DEFAULT_UPDATE_RATE_SEC),
        )
        self.api_client = api_client

    async def _async_update_data(self):
        try:
            devices = await self.api_client.update()
        except Exception as err:
            raise UpdateFailed(f"Error fetching data: {err}")
        # An empty or missing answer means the portal failed (e.g. a 500). Raising
        # keeps the last good data instead of replacing it with "no devices".
        if not devices:
            raise UpdateFailed("One2Track returned no device data")
        return devices

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    config = One2TrackConfig(
        username=entry.data[CONF_USER_NAME],
        password=entry.data[CONF_PASSWORD],
        id=entry.data[CONF_ID]
    )
    api = get_client(config)

    coordinator = GpsCoordinator(hass, api, entry)
    # Fails setup (and lets Home Assistant retry it) when the portal is down at
    # startup, instead of setting up entities without data.
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {"coordinator": coordinator}

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
