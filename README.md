# LIFAair LAM05 Home Assistant

[Polska wersja](README.pl.md)

Local air quality readings and air purifier control through the LIFAair LAM05 controller. No cloud,
no account, and the LIFAair app is optional.

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=remeyes&repository=LIFAair-LAM05-Home-Assistant&category=integration)
[![Config flow](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=lam05)

This is a custom integration, not a Home Assistant OS add-on. It works on every installation type,
including Home Assistant OS.

## What you can do

- See CO₂, particulates, TVOC and formaldehyde on dashboards, with history and long-term statistics.
- Turn the purifier on and off, and change its mode and speed.
- Build automations, for example Turbo when PM2.5 rises or Night mode at bedtime.
- Keep an eye on filter condition.

### Entities

| Entity | Details | Needs the purifier |
|---|---|---|
| CO2 | ppm | no |
| PM1 | µg/m³ | no |
| PM2.5 | µg/m³ | no |
| PM10 | µg/m³ | no |
| TVOC | µg/m³ | no |
| Formaldehyde | mg/m³ | no |
| Temperature | °C | yes |
| Humidity | % | yes |
| Pre-filter | % | yes |
| HEPA filter | % | yes |
| Carbon filter | % | yes |
| Purifier (fan) | on/off, speed in %, Smart / Night / Turbo | yes |
| Mode | Off, Smart, Night, Turbo, Manual | yes |
| Power | 0-121, the controller's own scale; switches to Manual | yes |
| Standard | US or CN air quality standard | no |
| Purifier connected, App Control | diagnostics | no |

The LAM05 also works on its own. Entities that need the purifier are then unavailable or unknown,
which is expected. Data refreshes every 10 seconds.

## Requirements

- LIFAair LAM05 (Broadlink device type `0x4ec2`). Other LIFAair models are not supported.
- Home Assistant 2025.3 or newer.
- A **2.4 GHz** Wi-Fi network with WPA2. The LAM05 does not support 5 GHz.
- **App Control** enabled in the controller's menu, otherwise it rejects commands. Readings work
  without it.

## 1. Connect the LAM05 to Wi-Fi

Skip this step if the controller is already on your network. Otherwise choose one of two ways:

| | A. LIFAair app | B. Script from this repo |
|---|---|---|
| You need | a phone with the app | a computer with Python 3.9 or newer |
| MAC address | last 6 characters, from the back of the LAM05 | not needed |
| Controller's IP address | look it up in the router | shown by the script |

### Option A: LIFAair app

1. Connect the phone to your 2.4 GHz network.
2. Add the LAM05 in the LIFAair app and follow its instructions. The app asks for the **last 6
   characters of the MAC address**, printed on the back of the LAM05.
3. Find the LAM05 in your router's device list by its MAC address and reserve its IP address.
4. Go to [step 2](#2-install-the-integration), then enter that IP address when adding the
   integration.

### Option B: script, without the app

You do not need the MAC address, neither here nor in the integration.

The controller picks up the network name and password from packets in the air, so the computer you
use must be on 2.4 GHz for a few minutes. Run the script on a regular computer, not on Home
Assistant OS. It needs Python 3.9 or newer and no extra libraries.

1. Connect the computer to 2.4 GHz. If both bands share one name, turn off 5 GHz in the router for
   now. Do not rename the 2.4 GHz network, because the LAM05 remembers that name.
2. Download [lam05_wifi.py](https://raw.githubusercontent.com/remeyes/LIFAair-LAM05-Home-Assistant/main/tools/lam05_wifi.py) and run it:

   ```bash
   python3 lam05_wifi.py
   ```

   On Windows use `py lam05_wifi.py`. The script checks the band and refuses to start on 5 GHz.
3. Enter the network name (`Nazwa sieci`) and password (`Hasło`). The script's messages are in
   Polish. The password can have up to 32 characters and stays hidden while you type.
4. On the LAM05 choose Settings → Wi-Fi connection and confirm, then press Enter in the script. Let
   it finish: it tries three transmission variants, up to 4 minutes in total.
5. `Połączony! IP: ...` means it worked. Reserve that IP address in your router and turn 5 GHz back
   on.

> During this step someone within radio range could read your Wi-Fi password. The original LIFAair
> app works the same way.

## 2. Install the integration

**HACS (recommended)**

1. Use the HACS button above, or in HACS open ⋮ → Custom repositories, add
   `https://github.com/remeyes/LIFAair-LAM05-Home-Assistant` and choose the type Integration.
2. Download **LIFAair LAM05** and restart Home Assistant.

**Manually:** copy `custom_components/lam05` to `config/custom_components/` and restart Home
Assistant.

## 3. Add the controller

Go to Settings → Devices & services → Add integration → **LIFAair LAM05** and enter the controller's
IP address. If the address changes later, add the integration again with the new one: the existing
entry is updated and nothing is duplicated.

## History and charts

Home Assistant records every LAM05 sensor by itself, so there is nothing to turn on. It keeps two
kinds of data:

- **Detailed history:** every change, kept for 10 days by default.
- **Long-term statistics:** hourly mean, minimum and maximum, kept without a time limit.

History starts when you add the integration. Periods when the LAM05 was offline stay empty.

### Charts on a dashboard

Entity IDs depend on your language and area, so replace the ones below with yours.

Add a card, choose Manual and paste one of these. The first shows a week of CO₂, the second a day of
particulates.

```yaml
type: statistics-graph
title: CO2, last 7 days
entities:
  - sensor.lam05_co2
period: hour
days_to_show: 7
stat_types:
  - mean
  - min
  - max
chart_type: line
```

```yaml
type: history-graph
title: Particulates, last 24 hours
hours_to_show: 24
entities:
  - sensor.lam05_pm1
  - sensor.lam05_pm2_5
  - sensor.lam05_pm10
```

### Data for other integrations and custom UIs

The data sits in the standard Home Assistant recorder, so anything that reads history or statistics
can use it, including custom chart cards.

In scripts and automations (Home Assistant 2025.6 or newer):

```yaml
action: recorder.get_statistics
data:
  statistic_ids:
    - sensor.lam05_co2
  start_time: "{{ now() - timedelta(days=7) }}"
  period: hour
  types:
    - mean
    - min
    - max
response_variable: lam05_history
```

In a custom card or panel:

```js
const stats = await hass.callWS({
  type: "recorder/statistics_during_period",
  start_time: new Date(Date.now() - 7 * 24 * 3600 * 1000).toISOString(),
  statistic_ids: ["sensor.lam05_co2"],
  period: "hour",
  types: ["mean", "min", "max"],
});
// stats["sensor.lam05_co2"] = [{ start, end, mean, min, max }, ...]
```

From outside Home Assistant use the
[REST API](https://developers.home-assistant.io/docs/api/rest/) (`/api/history/period`) with a
long-lived access token.

## Automation examples

Entity IDs depend on your language and area, so replace the ones below with yours.

```yaml
alias: Turbo when PM2.5 is high
triggers:
  - trigger: numeric_state
    entity_id: sensor.lam05_pm2_5
    above: 35
    for: "00:05:00"
actions:
  - action: fan.set_preset_mode
    target:
      entity_id: fan.lam05_purifier
    data:
      preset_mode: turbo
```

```yaml
alias: Open a window when CO2 is high
triggers:
  - trigger: numeric_state
    entity_id: sensor.lam05_co2
    above: 1200
    for: "00:10:00"
actions:
  - action: persistent_notification.create
    data:
      message: "CO2: {{ states('sensor.lam05_co2') }} ppm. Time to air the room."
```

Preset modes in automations: `auto` (Smart), `night`, `turbo`.

## Troubleshooting

**Home Assistant cannot connect, although the router shows the LAM05.** Home Assistant does not have
to be on 2.4 GHz, but the router must pass traffic between it and the LAM05. Some routers do not do
this for devices on 5 GHz.

- Test from Home Assistant, not from a laptop. A laptop on 5 GHz may get no reply even when Home
  Assistant works fine.
- Connect the Home Assistant server by cable or over 2.4 GHz.
- In the router turn off client isolation (AP isolation), then band steering (Smart Connect).
- After Wi-Fi changes, unplug the LAM05 for 10 seconds.

**The Wi-Fi script gets no confirmation.** Check that the computer is still on 2.4 GHz and that the
password is correct. Look for the LAM05 in the router too: a firewall can block only the
confirmation.

**The purifier is unavailable.** Check that it is powered on and paired with the LAM05. The Purifier
connected entity shows the current state.

**Commands are rejected.** Turn on App Control in the controller's menu.

Still stuck? [Open an issue](https://github.com/remeyes/LIFAair-LAM05-Home-Assistant/issues) with your Home Assistant
version and log entries for `lam05`. Remove passwords and other private data first.

## Status

| Part | Tested |
|---|---|
| Readings | yes, firmware 10026, Home Assistant 2026.12 |
| Purifier control | not yet in a running Home Assistant |
| Wi-Fi setup | transmission yes, from macOS; the script has not been tried on Windows or Linux |

This is an unofficial community project, not affiliated with LIFAair or Broadlink. It uses
[broadlink-async](https://github.com/DAB-LABS/broadlink-async).

Licensed under the [MIT License](LICENSE).
