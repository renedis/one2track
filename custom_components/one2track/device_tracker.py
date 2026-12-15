from homeassistant.components.device_tracker.config_entry import TrackerEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .common import DOMAIN
import logging

LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    LOGGER.debug(f"Coordinator data structure: {coordinator.data}")
    devices = coordinator.data
    async_add_entities([One2TrackTracker(coordinator, device) for device in devices], update_before_add=True)


class One2TrackTracker(CoordinatorEntity, TrackerEntity):
    def __init__(self, coordinator, device):
        super().__init__(coordinator)
        self._device = device
        self._attr_unique_id = f"one2track_tracker_{device['uuid']}"
        self._attr_name = f"One2Track {device['name']}"
        # Track last known values
        self._last_address = None
        self._last_status = None
        self._last_lat, self._last_lon = self._valid_position(
            device.get("last_location") or {}
        )
        if self._last_lat is not None:
            self._last_address = (device.get("last_location") or {}).get("address")
            self._last_status = device.get("status")

    def _get_device_data(self):
        if isinstance(self.coordinator.data, list):
            for device_data in self.coordinator.data:
                if device_data.get("uuid") == self._device["uuid"]:
                    return device_data
        elif isinstance(self.coordinator.data, dict):
            return self.coordinator.data.get(self._device["uuid"], {})
        return {}

    def _handle_coordinator_update(self) -> None:
        """Only trigger HA state update if lat/lon/address/status changed."""
        device_data = self._get_device_data()
        loc = device_data.get("last_location") or {}

        lat, lon = self._valid_position(loc)
        addr = loc.get("address")
        status = device_data.get("status")

        if lat is None:
            # No usable position (portal hiccup or no fix yet): keep showing
            # the last known one instead of jumping to 0,0 in the ocean.
            if status == self._last_status:
                return
            self._last_status = status
            super()._handle_coordinator_update()
            return

        if (
            self._last_lat != lat
            or self._last_lon != lon
            or self._last_address != addr
            or self._last_status != status
        ):
            self._last_lat = lat
            self._last_lon = lon
            self._last_address = addr
            self._last_status = status
            super()._handle_coordinator_update()
        else:
            # Block update if nothing relevant changed
            return

    @property
    def available(self) -> bool:
        """Stay available on the last known position while the portal is unreachable."""
        return self._last_lat is not None or super().available

    @property
    def latitude(self):
        return self._last_lat

    @property
    def longitude(self):
        return self._last_lon

    @property
    def battery_level(self):
        device_data = self._get_device_data()
        return (device_data.get("last_location") or {}).get("battery_percentage")

    @property
    def extra_state_attributes(self):
        device_data = self._get_device_data()
        return {
            "bron": "One2Track",
            "battery_level": (device_data.get("last_location") or {}).get("battery_percentage"),
            "breedtegraad": (device_data.get("last_location") or {}).get("latitude"),
            "lengtegraad": (device_data.get("last_location") or {}).get("longitude"),
            "gps_nauwkeurigheid": (device_data.get("last_location") or {}).get("accuracy"),
            "serial_number": self._device.get("serial_number"),
            "uuid": self._device.get("uuid"),
            "name": self._device.get("name"),
            "status": device_data.get("status", self._device.get("status")),
            "phone_number": self._device.get("phone_number"),
            "tariff_type": self._device.get("simcard", {}).get("tariff_type"),
            "balance_cents": self._device.get("simcard", {}).get("balance_cents"),
            "last_communication": (device_data.get("last_location") or {}).get("last_communication"),
            "last_location_update": (device_data.get("last_location") or {}).get("last_location_update"),
            "altitude": (device_data.get("last_location") or {}).get("altitude"),
            "location_type": (device_data.get("last_location") or {}).get("location_type"),
            "address": (device_data.get("last_location") or {}).get("address"),
            "signal_strength": (device_data.get("last_location") or {}).get("signal_strength"),
            "satellite_count": (device_data.get("last_location") or {}).get("satellite_count"),
            "host": (device_data.get("last_location") or {}).get("host"),
            "port": (device_data.get("last_location") or {}).get("port"),
        }

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self._device["name"])},
            "name": f"One2Track {self._device['name']}",
            "manufacturer": "One2Track",
            "model": "GPS watch",
            "sw_version": self._device.get("serial_number", "Unknown"),
        }

    @staticmethod
    def _valid_position(location):
        """Return (lat, lon) of a location, or (None, None) when it holds no real position."""
        try:
            lat = float(location.get("latitude"))
            lon = float(location.get("longitude"))
        except (TypeError, ValueError):
            return None, None
        if lat == 0.0 and lon == 0.0:
            return None, None
        return lat, lon
