<img src="https://raw.githubusercontent.com/renedis/one2track/main/custom_components/one2track/brand/icon.png" alt="One2Track" width="128" align="right">

# One2Track GPS watch
Home Assistant integration for One2Track GPS watches and trackers. It reads the data from the [One2Track web portal](https://www.one2trackgps.com/auth/users/sign_in).

## Features
 - Finds every watch in your One2Track account and adds each as a device
 - Device tracker with the watch position. It works with Home Assistant zones and can be linked to a person
 - Keeps the last known position when the watch is off or the portal can't be reached. The position never falls back to 0, 0
 - Logs in again by itself after the portal had an error
 - Sensors: battery level, address, location type (GPS/WIFI), phone number, serial number and SIM balance
 - Signal strength (%), satellite count and altitude, shown as graphs with long-term statistics
 - More sensors you can enable yourself: latitude, longitude, GPS accuracy, status, last communication, last location update, UUID, name, SIM type, host and port
 - Buttons to request a new location and to power off the watch
 - Device action "refresh location" for automations
 - Integration logo in Home Assistant (needs Home Assistant 2026.2 or newer)

## Feature roadmap (PRs welcome)
 - Add services:
   - Send message (through Home Assistant notify)
 - Set Dutch and English language files (base work done)
 - Optimise naming of sensors

# Installation
The best method is using HACS (https://hacs.xyz), called Marketplace in newer Home Assistant versions.
1.  Make sure you have HACS installed
2.  In HACS, click on the three dots in the upper right corner and click on **Custom repositories**
3.  In the repository field, fill in the link to this repository (https://github.com/renedis/one2track) and for category, select **Integration**. Click on **Add**
4.  Search for One2Track in HACS and install it
5.  Restart Home Assistant
6.  In Home Assistant go to **Settings → Devices & services → Add integration** and add One2Track
7.  Enter the username and password you use in the One2Track app or on the website
8.  Optional: link the watch to a person under **Settings → People**, so the person shows on the map

# Example
![Example](https://community-assets.home-assistant.io/original/4X/8/1/3/813fb34f4f0613381a3467cd35833b3b00de2657.png)
