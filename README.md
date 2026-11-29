# AlphaESS Modbus TCP - Home Assistant Integration

<img src="https://raw.githubusercontent.com/PlainSeer/ha-alphaess-modbus-tcp/main/custom_components/alphaess_modbus/brand/icon.png" alt="AlphaESS icon" width="96" height="96">

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/release/PlainSeer/ha-alphaess-modbus-tcp.svg)](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/releases)
[![Release downloads](https://img.shields.io/github/downloads/PlainSeer/ha-alphaess-modbus-tcp/total?label=release%20downloads)](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Repository](https://github.com/PlainSeer/ha-alphaess-modbus-tcp) · [Issues](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/issues) · [Moving from the previous repository](docs/hacs-migration.md)

Local Home Assistant integration for **AlphaESS solar inverters** (SMILE-M5, SMILE5, SMILE-G3, SMILE-Hi, SMILE-B3 series) via **Modbus TCP**.

No cloud account required. All communication is direct to the inverter on your local network.

> [!WARNING]
> ## USE AT YOUR OWN RISK
> **This is an unofficial community-maintained integration, not an AlphaESS product or a supported service. There is no guarantee of fitness, reliability or compatibility with your installation.**
>
> **The integration includes controls that write to your inverter's Modbus registers.** Its derived sensors are passive, but the integration as a whole is not read-only. Incorrect settings, incompatible firmware or conflicting control automations can cause unexpected charging, discharging or export, financial loss, or damage to equipment.
>
> Keep a restorable Home Assistant backup and understand your existing inverter controls before installing or updating. Review changes and verify your own installation after updating. Automated test success is not a safety certification.
>
> **You are responsible for deciding whether to use this software and for its operation on your equipment.** It is provided “as is”, without warranty, subject to the terms of the [MIT licence](LICENSE).


## Dashboard preview

The AlphaESS dashboard provides three Home Assistant views: **Main**, **Readings** and **Diagnostics**. On phones, Main starts with the flow and four summary readings, Force charging, Force discharging and Dispatch.

**Main** keeps the four-node flow and its battery charge, health, temperature and work-mode readings together. Force charging/discharging, export/import, Peak Shaving, operating settings, schedules and maintenance are on the same page. **Readings** contains daily energy, solar strings, battery details, filtered power and house-energy estimates. Diagnostics remains separate.

![AlphaESS Main — light theme with daytime example data](https://raw.githubusercontent.com/PlainSeer/ha-alphaess-modbus-tcp/8dc2acd8e9efa9e95f43aafbd9c827b1f4f6826b/docs/images/dashboard-main.png)

<details>
<summary>Readings, Diagnostics and phone previews</summary>

![AlphaESS Readings — light theme with daytime example data](https://raw.githubusercontent.com/PlainSeer/ha-alphaess-modbus-tcp/8dc2acd8e9efa9e95f43aafbd9c827b1f4f6826b/docs/images/dashboard-readings.png)

![AlphaESS Diagnostics — light theme with daytime example data](https://raw.githubusercontent.com/PlainSeer/ha-alphaess-modbus-tcp/8dc2acd8e9efa9e95f43aafbd9c827b1f4f6826b/docs/images/dashboard-diagnostics.png)

<img src="https://raw.githubusercontent.com/PlainSeer/ha-alphaess-modbus-tcp/8dc2acd8e9efa9e95f43aafbd9c827b1f4f6826b/docs/images/dashboard-mobile.png" alt="AlphaESS Main on a 390-pixel phone viewport — light theme with daytime example data" width="390">

</details>

Images use the production flow card and representative native panels with example readings; they are not screenshots of a connected inverter. Native card appearance follows your HA version and theme.

After integration setup, an **AlphaESS** dashboard is created automatically. The default dashboard follows integration updates, including new sensors and layout changes. Manual edits to this default are replaced after backup; use a separate dashboard copy for permanent customisations. YAML and unrelated dashboards are preserved. [Setup, migration and rollback](docs/saved-dashboard.md).

**Manage AlphaESS dashboard automatically** is available in the integration options (enabled by default). Switch it off to keep the existing dashboard without automatic creation or layout updates. All inverters share this preference: one opted-out entry pauses management of the shared dashboard. Changing it does not reload inverter control or change PredBat settings or register writes. See [automatic management and save recovery](docs/saved-dashboard.md#automatic-management).

## About this project

Maintained by [PlainSeer](https://github.com/PlainSeer).

**PlainSeer/ha-alphaess-modbus-tcp** is an independently maintained repository, continuing the previous [PlainSeer fork](https://github.com/PlainSeer/ha-alphaess-modbus). Its history derives from [Senalse's integration](https://github.com/senalse/ha-alphaess-modbus) at v1.14.0. The original Python integration is Senalse's work, based on [Axel Koegler's Hillview AlphaESS YAML package](https://projects.hillviewlodge.ie/alphaess/).

This project maintains the integration and selectively adopts useful HA-side improvements while preserving existing entities, configuration compatibility and working inverter controls. The complete Git history, original attribution and MIT licence are retained.

### Sensors and feature guides

The following derived sensors use data already read by the integration. They do not add register reads or writes, change polling, or replace existing entities and controls.

| Sensor | Purpose and limitations |
| --- | --- |
| Current House Load Filtered / Current PV Production Filtered | Smooth the existing power calculations, in watts. These displayed values do not drive inverter controls. |
| Excess Power | Filtered PV minus filtered house load, clamped at zero. An estimate, not an export command or a guarantee of available inverter capacity. |
| Battery Full | On when existing raw battery status is `1` (charging not permitted, discharging permitted), matching Hillview. Invalid, missing or unrecognised status makes it unavailable. |
| Today's House Energy | Daily import − export + PV − battery charged + battery discharged. Includes AC PV once; this balance can decrease during the day. |
| House Energy Since Tracking | Accumulates from zero when first enabled using existing counter changes and observed AC-PV power. **Not lifetime house consumption.** |
| House Load Energy Today (Accumulated) | Integrates existing raw house-load power into kWh. Only increases within a day, resets at HA-local midnight, and restores same-day totals after restart. |

The displayed power filters use 80% previous value and 20% new value on source-value changes; unchanged values do not advance them. They initialise from current readings after restart and reset after unavailable input.

Current House Load combines separately read PV, battery and grid power. With the inverter in UPS mode, grid power supplies the house-load reading while grid power exceeds 10 W in magnitude. Near zero grid power, the calculation uses the PV and battery balance. A negative calculated balance is treated as an inconsistent sample. Display and daily accumulation retain the last accepted reading for at most 10 seconds, with `estimated: true` and `sample_status: estimated` on Current House Load. After that limit power reports unknown; the daily counter retains its known amount, sets `accumulation_paused: true` and flags the omitted interval as incomplete. Missing/failed reads do not qualify for a power estimate. Before any daily amount is known, that counter remains unavailable. Controllers use fresh accepted power samples, rather than held values, and skip inconsistent samples without resetting a session solely for that reason. Existing mode/SoC safety actions and dispatch deadlines still apply.

v1.21.3 retains v1.21.3b3's withdrawal of the amplitude-only upward-step confirmation rule introduced in v1.21.3b2. Finite non-negative balances are accepted immediately, including large, short, ramping and changing loads. `sample_reason` distinguishes `valid`, `negative_balance` and `missing`; `valid` means an accepted calculation, not independent verification of the inverter's internal timing. Positive register-lag artifacts remain an open limitation and can also be held during a following negative sample. The filtered sensor smooths the same readings and is not an independent measurement. Omitted energy intervals are not backfilled. PredBat or another consumer must handle genuine unknown power explicitly; this integration correction does not change consumer code, historical statistics or counter-restoration policy.

Energy estimates can have gaps and do not automatically replace existing helpers or automations. The accumulated daily sensor starts when enabled; missing/stale samples and gaps over 60 seconds are omitted and flagged as `incomplete_day`. See the [energy calculations and limitations](docs/passive-house-energy.md) before using these sensors.

[Optional Peak Shaving](docs/peak-shaving.md) uses existing dispatch controls when explicitly enabled. It is **off by default and after restart**, simulation-tested rather than hardware-tested, and cannot guarantee a hard import cap.

See the [feature comparison](docs/hillview-parity.md) for supported features and differences.

### Optional AC PV meter counter (v1.21.4b1 beta)

[Issue #16](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/issues/16) reports AC-coupled PV production accumulating in `0x0092` rather than the existing `0x0090` counter. The integration exposes **PV Meter Energy (0x0092)** (`total_energy_pv_meter_0092`) with a separate identity. It is **disabled and not polled by default**. Existing counters, daily calculations and inverter controls are unchanged.

To test it, find the disabled sensor under the AlphaESS device's entities and enable it. **Home Assistant can reload the integration when an entity is enabled; do this while no dispatch is active.** The new sensor then reads only `0x0092–0x0093`, once per 60 seconds in normal polling mode (adjusted by the configured polling multiplier). It uses the existing shared Modbus connection, adds no writes, and is read separately from existing blocks. A failed read makes only the new counter unknown and waits a full interval before retrying. A slow or timed-out optional read can still delay a poll cycle while enabled.

AlphaESS documents `0x0090` as energy fed to grid (PV) and `0x0092` as energy consumed from grid (PV). Some AC-coupled installations report production in `0x0092`; the physical direction needs validation. Compare each counter's **increase over the same daylight and overnight periods** with integrated AC PV meter power and the PV inverter's own energy reading, if available. Do not compare lifetime totals against a daily total, add the new counter to existing PV energy totals, or select it as an Energy dashboard source until its meaning is confirmed. Neither lifetime PV-meter counter feeds the current daily PV or accumulated house-load calculation.

### Optional house-load comparisons (v1.21.4b2 beta)

For [issue #10](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/issues/10), the integration includes **House Load Median 5 (Comparison)** and **House Load Battery Step (Comparison)**. Both are diagnostic sensors, **disabled by default**, using existing completed power polls without additional Modbus requests. Existing house-load readings, filtered readings, energy totals and control inputs remain unchanged. These are experimental estimates: both can hide genuine short loads, including loads supplied by the battery, and neither proves a peak is false.

See the [comparison guide](docs/house-load-comparisons.md) for enabling, time limits, gap handling, recorded attributes and test cases. Home Assistant can reload the integration when a disabled entity is enabled; enable test sensors while no dispatch is active. Compare alongside the existing sources; do not replace working PredBat or other control inputs. Energy comparisons are offline in this beta, with no additional energy totals or historical repair.

### Validation

The test workflow covers HA 2026.10.4 / Python 3.14 and HA 2024.12.5 / Python 3.12, alongside HACS and hassfest validation. See the pull request checks for each change. These tests use an in-memory coordinator, not a connected inverter. They do not certify every inverter model, firmware, HA version or operating mode.

---

## Features

Version-specific changes and acknowledgements are recorded in the [release notes](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/releases).

- **Power, energy and diagnostic sensors** - real-time power flows, battery SoC/SoH, cell voltages, temperatures, voltages, energy totals, daily energy summaries, dispatch diagnostics, grid safety parameters, faults & warnings
- **Force Charging** - charge battery from grid at configurable power (kW), duration, and cutoff SoC
- **Force Charging Hold** - keeps the Force Charging session active for the configured duration
- **Force Discharging** - discharge battery at configurable power, duration, and cutoff SoC; automatically stops 1% above the cutoff and resets dispatch so the inverter returns to self-consumption without any grid draw
- **Force Discharging Hold** - keeps Force Discharging running for the full configured duration instead of stopping early when the SoC target is reached
- **Force Export** - export to grid at a target feed-in rate (kW); battery discharge is dynamically adjusted for live house load and PV so the grid sees the configured power; stops automatically when the duration expires or battery reaches the cutoff SoC
- **Force Export Hold** - keeps the Force Export session active for the configured duration
- **Force Import** - import from grid at a configurable target kW, dynamically adjusting battery charge to offset live PV so total grid draw stays at the target; stops at cutoff SoC
- **Force Import Hold** - keeps the Force Import session active for the configured duration
- **Peak Shaving (optional)** - off by default; uses existing dispatch controls to reduce grid import towards a target. Optional controls allow charging below that target, setting a discharge floor and timing the session. See [setup, behaviour and simulation limits](docs/peak-shaving.md) before enabling.
- **Excess Export** - charge the battery with PV power that would otherwise be clipped by the inverter AC output limit; automatically pauses when the house starts drawing from the grid and resumes once PV recovers
- **Dispatch PV Enabled** - enable or disable the inverter's PV coupling during an active dispatch (useful for shedding solar in negative-price periods); defaults to on (PV enabled). Toggling it while a dispatch is running applies immediately; otherwise it takes effect on the next dispatch
- **Battery cell health** - min/max cell voltages polled every 60 s; charge/discharge cutoff voltages, module count, capacity, and type available as diagnostic sensors
- **Dispatch diagnostics** - energy flow direction (human-readable), PV switch state, frequency dispatch flag, power, and frequency
- **Charging / Discharging time periods** - configure up to two charge and discharge windows
- **Dispatch mode selector** - Battery only, SoC Control, Load Following, Maximise Output, and more
- **Max Feed to Grid** - set grid export limit as % of installed PV capacity
- **Date & Time sync** - sync inverter clock to Home Assistant system time
- **Sync Dispatch State** - clear stale dispatch controls after a direct inverter read; preserve live paused controllers and never turn dispatch switches on

Development dispatch lifecycle changes, service-error behavior, reload handling and
retry semantics are documented in [Dispatch lifecycle](docs/dispatch-lifecycle.md).

---

## Requirements

- AlphaESS inverter with **Modbus TCP enabled** on port 502
- Inverter reachable on your local network (wired LAN or powerline recommended)
- Home Assistant **2024.10 or newer**
- HACS is needed for the HACS installation method. Home Assistant 2026.11 and later also include Marketplace.

---

## Installation

Moving from the previous PlainSeer repository? Read the [HACS migration guide](docs/hacs-migration.md) first.

### Via HACS (recommended)

1. Open HACS in Home Assistant
2. Go to **Integrations** → click the three-dot menu → **Custom Repositories**
3. Add `https://github.com/PlainSeer/ha-alphaess-modbus-tcp` - category: **Integration**
4. Click **Download** on the AlphaESS Modbus TCP card
5. Restart Home Assistant

### Via Home Assistant Marketplace

On Home Assistant 2026.11 or later, open Marketplace and select AlphaESS Modbus TCP. Verify the listing links to the PlainSeer repository before installing.

### Manual

1. Download the latest release from the [Releases page](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/releases)
2. Copy the `custom_components/alphaess_modbus` folder into your HA config directory under `custom_components/`
3. Restart Home Assistant

---

## Setup

To change the inverter address, port or slave ID on Home Assistant 2024.11 or later, use **Reconfigure** in the AlphaESS integration entry menu. Change connection settings when dispatch is idle because a successful change reloads the entry.

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **AlphaESS Modbus TCP**
3. Fill in the details:

| Field | Default | Notes |
|-------|---------|-------|
| Inverter IP Address | - | Use a DHCP reservation for a stable address |
| Modbus Port | `502` | Change only if you've modified the inverter setting |
| Slave ID | `85` | Standard for AlphaESS inverters |

4. Click **Submit** - Home Assistant will test the connection before saving

### Multiple Inverters

To run two AlphaESS inverters with the same Home Assistant instance:

1. Add the integration a second time: **Settings → Devices & Services → Add Integration**, search for **AlphaESS Modbus TCP**, and enter the second inverter's IP address.
2. Immediately rename each device so entity IDs reflect the device name: **Settings → Devices & Services → [device] → pencil icon**. For example, rename one to "AlphaESS Roof" and the other to "AlphaESS Garage".
3. Home Assistant updates all entity IDs automatically - `sensor.alphaess_inverter_*` becomes `sensor.alphaess_roof_*` and `sensor.alphaess_garage_*`.
4. Each integration instance maintains its own Modbus TCP connection. The inverter one-connection limit applies per device - the two instances do not share a connection and do not interfere with each other.

---

## Poll Intervals

Each sensor has a base poll interval. The coordinator runs a master loop (2 s by default); contiguous registers due in the same cycle are batched into a single Modbus read. Individual registers are skipped when their own `scan_interval` hasn't elapsed yet.

The base intervals in the table below are the minimum achievable intervals. A register can only be read when the master loop fires, so in Normal mode (2 s loop) the effective floor is 2 s -- the 1 s entries are only read every 1 s when Fast mode is active. Actual intervals also scale with the Poll Mode multiplier (see [Poll Speed](#poll-speed) below).

| Base Interval | Sensors |
|---------------|---------|
| **1 s** | Grid Power, Battery Power, Active Power PV Meter, PV String 1–4 Power, PV Total Power *(disabled by default)* |
| **5 s** | Grid Power Phase A/B/C, Grid Voltage Phase A/B/C, Inverter Work Mode, Inverter Power L1/L2/L3 + total, System Fault, Inverter Warning 1/2, Inverter Fault 1/2, Battery Warning/Fault, Max Feed to Grid, Dispatch registers (including Dispatch Energy Flow Direction, Freq Dispatch Flag), dispatch PV switch, freq dispatch power/frequency *(last two disabled by default)* |
| **10 s** | Battery SoC, Battery SoH, Battery min/max cell temps, Battery max charge/discharge current, Charging Time Period Control, Charging Cutoff SoC |
| **30 s** | Grid Frequency, Charging/Discharging period start/stop times, Discharging Cutoff SoC |
| **60 s** | Inverter Temperature, Battery Voltage/Current/Status, Battery min/max cell voltages, Battery Remaining Time *(disabled)*, Battery relay status *(disabled)*, PV String Voltage & Current, Energy Totals, Version strings, Grid safety registers (OVP/UVP/OFP/UFP) *(disabled)*, Network settings *(disabled)* |
| **300 s** | Battery charge/discharge cutoff voltages, Battery module count, Battery capacity, Battery type *(all disabled by default)* |

### Poll Speed

The integration offers three poll speed presets, configurable via the integration's **Configure** button in Settings → Devices & Services:

| Preset | Coordinator loop | Scan interval multiplier | Use case |
|--------|-----------------|--------------------------|----------|
| Slow | 2 s | 3.0 (configurable) | RS485 converters prone to timeouts; reduces Modbus transaction rate |
| Normal | 2 s | 1.0 (fixed) | Default; suitable for wired LAN |
| Fast | 1 s | 0.5 (configurable) | Tighter real-time control (Excess Export, SoC cutoffs); roughly doubles transaction rate |

The Slow and Fast multipliers can be adjusted in the options form (range 0.25-10.0, step 0.25). Fast mode on low-spec hardware (Raspberry Pi 3 or similar) may impact Home Assistant performance due to the increased polling rate.

### Model Variants

The integration supports two model variants, configurable via the integration's **Configure** button in Settings → Devices & Services:

| Variant | Inverter models |
|---------|----------------|
| Standard | All AlphaESS models except B3/B3PLUS (default) |
| SMILE-B3 / SMILE-B3-PLUS | SMILE-B3 and SMILE-B3-PLUS only |

B3 and B3PLUS inverters report some registers with different scale factors. Selecting the wrong variant will show incorrect values for grid voltage and inverter power registers. If you own a SMILE-B3 or SMILE-B3-PLUS, select that variant after installation.

---

## Entities

### Sensors (read-only)

Some diagnostic sensors are disabled by default and can be turned on individually in HA under Settings → Devices & Services → [device] → entities. Sensors marked *(disabled)* below are off by default.

#### Power (real-time)

These sensors have a 1 s `scan_interval` but the master loop runs at 2 s in Normal mode, so the effective update rate is 2 s by default. Selecting Fast mode reduces the loop to 1 s, achieving the full 1 s rate.

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Grid Power | W | 2 s (1 s Fast) | Positive = import from grid, negative = export to grid |
| Battery Power | W | 2 s (1 s Fast) | Power to/from battery |
| Active Power PV Meter | W | 2 s (1 s Fast) | PV generation measured at the meter point |
| PV String 1 Power | W | 2 s (1 s Fast) | |
| PV String 2 Power | W | 2 s (1 s Fast) | |
| PV String 3 Power | W | 2 s (1 s Fast) | |
| PV String 4 Power | W | 2 s (1 s Fast) | |
| PV Total Power (Inverter) *(disabled)* | W | 2 s (1 s Fast) | Sum of all PV strings per inverter register 0x0453 |
| Current PV Production | W | calculated | Sum of all PV string powers + PV meter |
| Current House Load | W | calculated | Net house consumption derived from grid, battery, and PV |

#### Grid

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Grid Frequency | Hz | 30 s | |
| Grid Power Phase A | W | 5 s | |
| Grid Power Phase B | W | 5 s | |
| Grid Power Phase C | W | 5 s | |
| Grid Voltage Phase A | V | 5 s | |
| Grid Voltage Phase B | V | 5 s | |
| Grid Voltage Phase C | V | 5 s | |
| Grid Current Phase A | A | 5 s | Inverter-reported current; sign convention depends on inverter/meter |
| Grid Current Phase B | A | 5 s | Inverter-reported current; sign convention depends on inverter/meter |
| Grid Current Phase C | A | 5 s | Inverter-reported current; sign convention depends on inverter/meter |
| Max Feed to Grid | % | 5 s | Grid export limit as % of installed PV capacity |

#### Inverter

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Inverter Work Mode | - | 5 s | Operating mode code |
| Inverter Power L1 | W | 5 s | |
| Inverter Power L2 | W | 5 s | |
| Inverter Power L3 | W | 5 s | |
| Inverter Power | W | 5 s | Total AC output |
| Inverter Temperature | °C | 60 s | |
| Backup Inverter Power L1 *(disabled)* | W | 5 s | Backup output per phase |
| Backup Inverter Power L2 *(disabled)* | W | 5 s | |
| Backup Inverter Power L3 *(disabled)* | W | 5 s | |
| Backup Inverter Power *(disabled)* | W | 5 s | Total backup output |

#### PV Strings

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| PV String 1 Voltage | V | 60 s | |
| PV String 1 Current | A | 60 s | |
| PV String 2 Voltage | V | 60 s | |
| PV String 2 Current | A | 60 s | |
| PV String 3 Voltage | V | 60 s | |
| PV String 3 Current | A | 60 s | |
| PV String 4 Voltage | V | 60 s | |
| PV String 4 Current | A | 60 s | |
| PV Capacity Storage *(disabled)* | W | 60 s | Battery storage PV nameplate capacity |
| PV Capacity of Grid Inverter *(disabled)* | W | 60 s | Grid inverter PV nameplate capacity |
| CT Rate PV Meter *(disabled)* | - | 60 s | CT ratio for PV meter |
| CT Rate Grid Meter *(disabled)* | - | 60 s | CT ratio for grid meter |

#### Battery

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Battery State of Charge | % | 10 s | |
| Battery State of Health | % | 10 s | |
| Battery Min Cell Temp | °C | 10 s | Lowest cell temperature in pack |
| Battery Max Cell Temp | °C | 10 s | Highest cell temperature in pack |
| Battery Max Charge Current | A | 10 s | BMS-reported maximum |
| Battery Max Discharge Current | A | 10 s | BMS-reported maximum |
| Battery Voltage | V | 60 s | Pack terminal voltage |
| Battery Current | A | 60 s | Pack current |
| Battery Status | - | 60 s | Human-readable BMS status with raw value, e.g. "Charging + Discharging (257)" |
| Battery Remaining Time | min | 60 s | |
| Battery Min Cell Voltage | V | 60 s | Lowest cell voltage in pack (3 d.p.) |
| Battery Max Cell Voltage | V | 60 s | Highest cell voltage in pack (3 d.p.) |
| Battery Relay Status *(disabled)* | - | 60 s | BMS relay state |
| Battery Charge Cutoff Voltage *(disabled)* | V | 5 min | Hardware upper voltage limit from BMS |
| Battery Discharge Cutoff Voltage *(disabled)* | V | 5 min | Hardware lower voltage limit from BMS |
| Battery Module Count *(disabled)* | - | 5 min | Number of battery modules installed |
| Battery Capacity *(disabled)* | kWh | 5 min | Pack nameplate capacity |
| Battery Type *(disabled)* | - | 5 min | Battery type code from BMS |

#### Energy Totals (lifetime)

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Total Energy from PV | kWh | 60 s | Lifetime PV generation |
| Total Energy Feed to Grid (Meter) | kWh | 60 s | Lifetime export measured at grid meter |
| Total Energy Consumption from Grid (Meter) | kWh | 60 s | Lifetime import measured at grid meter |
| Total Energy Feed to Grid (PV) | kWh | 60 s | Lifetime export measured at PV meter |
| Total Energy Charge Battery | kWh | 60 s | Lifetime energy delivered into battery |
| Total Energy Discharge Battery | kWh | 60 s | Lifetime energy drawn from battery |
| Total Energy Charge Battery from Grid | kWh | 60 s | Lifetime grid-to-battery energy |

#### Daily Energy

These sensors reset each day at midnight using the inverter's lifetime cumulative totals as a baseline. State is preserved across HA restarts. Today's PV Generation also accumulates AC-coupled inverter generation via a Riemann sum; the `ac_accumulated_kwh` attribute on that sensor shows the AC portion separately.

| Entity | Unit | Description |
|--------|------|-------------|
| Today's Energy Feed to Grid | kWh | Energy exported to grid today |
| Today's Energy from Grid | kWh | Energy imported from grid today |
| Today's PV Generation | kWh | Total PV energy generated today (DC strings + AC-coupled) |
| Today's Battery Charged | kWh | Energy delivered into battery today |
| Today's Battery Discharged | kWh | Energy drawn from battery today |
| Today's Battery Charged from Grid | kWh | Grid-to-battery energy today |

#### Faults & Warnings

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| System Fault | - | 5 s | Active fault code (0 = no fault) |
| Inverter Warning 1 | - | 5 s | Inverter warning bitmask |
| Inverter Warning 2 | - | 5 s | |
| Inverter Fault 1 | - | 5 s | Inverter fault bitmask |
| Inverter Fault 2 | - | 5 s | |
| Battery Warning | - | 5 s | BMS-level battery warning |
| Battery Fault | - | 5 s | BMS-level battery fault |
| Battery 1 Warning *(disabled)* | - | 5 s | Per-module warning, modules 1–6 |
| Battery 2 Warning *(disabled)* | - | 5 s | |
| Battery 3 Warning *(disabled)* | - | 5 s | |
| Battery 4 Warning *(disabled)* | - | 5 s | |
| Battery 5 Warning *(disabled)* | - | 5 s | |
| Battery 6 Warning *(disabled)* | - | 5 s | |
| Battery 1 Fault *(disabled)* | - | 5 s | Per-module fault, modules 1–6 |
| Battery 2 Fault *(disabled)* | - | 5 s | |
| Battery 3 Fault *(disabled)* | - | 5 s | |
| Battery 4 Fault *(disabled)* | - | 5 s | |
| Battery 5 Fault *(disabled)* | - | 5 s | |
| Battery 6 Fault *(disabled)* | - | 5 s | |

#### Dispatch & Diagnostics

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Dispatch Start | - | 5 s | 1 = dispatch active, 0 = stopped |
| Dispatch Active Power | W | 5 s | Current dispatch power (offset-decoded; negative = charge) |
| Dispatch Reactive Power | W | 5 s | |
| Dispatch Mode | - | 5 s | Current dispatch mode code |
| Dispatch SoC | % | 5 s | Current SoC target |
| Dispatch Time | s | 5 s | Remaining dispatch duration |
| Dispatch Energy Flow Direction | - | 5 s | Human-readable flow direction: PV to Grid, Battery to Grid, Grid to Battery, etc. |
| Freq Dispatch Flag | - | 5 s | 0 = Normal, 1 = frequency dispatch active |
| Dispatch PV Switch | - | 5 s | PV switch state during dispatch |
| Freq Dispatch Power *(disabled)* | W | 5 s | Frequency dispatch power setpoint |
| Freq Dispatch Frequency *(disabled)* | Hz | 5 s | Frequency dispatch trigger frequency |
| Force Charging Countdown | min | 5 s | Live remaining time when Force Charging is active; 0 otherwise |
| Force Discharging Countdown | min | 5 s | Live remaining time when Force Discharging is active; 0 otherwise |
| Force Export Countdown | min | 5 s | Live remaining time when Force Export is active; 0 otherwise |
| Force Import Countdown | min | 5 s | Live remaining time when Force Import is active; 0 otherwise |

#### Scheduling - Charging / Discharging Periods

These are read-only sensor views of the scheduling registers. The writable equivalents are the Time and Number entities listed under Controls below.

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Charging Time Period Control | - | 10 s | Mode code: 0 = Disable, 1 = Grid Charging, 2 = Discharge Time Control, 3 = Both |
| Charging Cutoff SoC | % | 10 s | Stop charging at this SoC |
| Charging Period 1 Start Hour | h | 30 s | |
| Charging Period 1 Stop Hour | h | 30 s | |
| Charging Period 2 Start Hour | h | 30 s | |
| Charging Period 2 Stop Hour | h | 30 s | |
| Charging Period 1 Start Minute | min | 30 s | |
| Charging Period 1 Stop Minute | min | 30 s | |
| Charging Period 2 Start Minute | min | 30 s | |
| Charging Period 2 Stop Minute | min | 30 s | |
| Discharging Cutoff SoC | % | 30 s | Stop discharging at this SoC |
| Discharging Period 1 Start Hour | h | 30 s | |
| Discharging Period 1 Stop Hour | h | 30 s | |
| Discharging Period 2 Start Hour | h | 30 s | |
| Discharging Period 2 Stop Hour | h | 30 s | |
| Discharging Period 1 Start Minute | min | 30 s | |
| Discharging Period 1 Stop Minute | min | 30 s | |
| Discharging Period 2 Start Minute | min | 30 s | |
| Discharging Period 2 Stop Minute | min | 30 s | |

#### Inverter & System Info

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Inverter Serial Number | - | 60 s | |
| Inverter Version | - | 60 s | DSP firmware version string |
| Inverter ARM Version | - | 60 s | ARM firmware version string |
| BMS Version | - | 60 s | Formatted as V1.65 |
| LMU Version | - | 60 s | Formatted as V1.65 |
| ISO Version | - | 60 s | Formatted as V1.65 |
| EMS Version | - | 60 s | Combined from four sub-registers, e.g. V1.0.23R1 |
| EMS Version High *(disabled)* | - | 60 s | Raw EMS major version component |
| EMS Version Middle *(disabled)* | - | 60 s | |
| EMS Version Low *(disabled)* | - | 60 s | |
| EMS Version Low Suffix *(disabled)* | - | 60 s | |
| System Time YYMM *(disabled)* | - | 5 s | Raw year/month packed register |
| System Time DDHH *(disabled)* | - | 5 s | Raw day/hour packed register |
| System Time MMSS *(disabled)* | - | 5 s | Raw minute/second packed register |

#### Network (all disabled by default)

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Modbus Baud Rate *(disabled)* | - | 60 s | |
| IP Method *(disabled)* | - | 60 s | DHCP or Static |
| Local IP *(disabled)* | - | 60 s | Dotted-decimal IP address, e.g. 10.0.0.209 |
| Subnet Mask *(disabled)* | - | 60 s | Dotted-decimal subnet mask |
| Gateway *(disabled)* | - | 60 s | Dotted-decimal gateway address |

#### Grid Safety (all disabled by default)

| Entity | Unit | Poll | Description |
|--------|------|------|-------------|
| Grid Regulation *(disabled)* | - | 60 s | Grid standard code |
| Overvoltage Protection L1 *(disabled)* | V | 60 s | |
| Overvoltage Protection L1 Time *(disabled)* | ms | 60 s | |
| Overvoltage Protection L2 *(disabled)* | V | 60 s | |
| Overvoltage Protection L2 Time *(disabled)* | ms | 60 s | |
| Overvoltage Protection L3 *(disabled)* | V | 60 s | |
| Overvoltage Protection L3 Time *(disabled)* | ms | 60 s | |
| Overvoltage Protection 10min *(disabled)* | V | 60 s | 10-minute average overvoltage threshold |
| Overvoltage Protection 10min Time *(disabled)* | s | 60 s | |
| Undervoltage Protection L1 *(disabled)* | V | 60 s | |
| Undervoltage Protection L1 Time *(disabled)* | ms | 60 s | |
| Undervoltage Protection L2 *(disabled)* | V | 60 s | |
| Undervoltage Protection L2 Time *(disabled)* | ms | 60 s | |
| Undervoltage Protection L3 *(disabled)* | V | 60 s | |
| Undervoltage Protection L3 Time *(disabled)* | ms | 60 s | |
| Overfrequency Protection L1 *(disabled)* | Hz | 60 s | |
| Overfrequency Protection L1 Time *(disabled)* | ms | 60 s | |
| Overfrequency Protection L2 *(disabled)* | Hz | 60 s | |
| Overfrequency Protection L2 Time *(disabled)* | ms | 60 s | |
| Overfrequency Protection L3 *(disabled)* | Hz | 60 s | |
| Overfrequency Protection L3 Time *(disabled)* | ms | 60 s | |
| Underfrequency Protection L1 *(disabled)* | Hz | 60 s | |
| Underfrequency Protection L1 Time *(disabled)* | ms | 60 s | |
| Underfrequency Protection L2 *(disabled)* | Hz | 60 s | |
| Underfrequency Protection L2 Time *(disabled)* | ms | 60 s | |
| Underfrequency Protection L3 *(disabled)* | Hz | 60 s | |
| Underfrequency Protection L3 Time *(disabled)* | ms | 60 s | |

### Diagnostic readings

Battery Power and Battery Current are positive on discharge and negative on charge. Battery Status includes separate raw charge and discharge flags, and Inverter Work Mode Name labels the existing numeric mode. The optional System Mode diagnostic shows the inverter's configured AC, DC or Hybrid coupling.

The additional BMS, PV Inverter Energy, PV System Total Energy and System Mode readings are polled individually only when their entities are enabled. Confirm register support and meter direction on the target model before using a new diagnostic as an automation or Energy dashboard input.

### Controls

| Entity | Type | Description |
|--------|------|-------------|
| Force Charging | Switch | Charge battery from grid at configured power/duration/cutoff SoC |
| Force Charging Hold | Switch | Keeps the Force Charging session active for the configured duration |
| Force Discharging | Switch | Discharge battery at configured power/duration/cutoff SoC; auto-stops ~1% above cutoff to guarantee no grid draw during transition |
| Force Discharging Hold | Switch | Keeps Force Discharging running for the full configured duration; prevents early stop when the SoC target is reached |
| Force Export | Switch | Export to grid at a target feed-in rate (kW); battery discharge dynamically adjusted for live house load and PV; stops when duration expires or battery hits cutoff SoC |
| Force Export Hold | Switch | Keeps the Force Export session active for the configured duration |
| Force Import | Switch | Import from grid at a target kW, dynamically adjusted for live PV so total grid draw stays at the target; stops at cutoff SoC |
| Force Import Hold | Switch | Keeps the Force Import session active for the configured duration |
| Force Import Pause | Binary sensor | On when Force Import is automatically paused; resumes automatically when conditions are met |
| Dispatch | Switch | Generic dispatch - mode, power, SoC target, and duration all configurable independently |
| Excess Export | Switch | Charge battery with PV power that would otherwise be clipped by the AC output limit; auto-pauses when house draws from grid, auto-resumes when PV recovers |
| Excess Export Pause | Binary sensor | On when Excess Export has automatically paused due to grid import |
| Excess Export Duration | Number | Optional auto-stop in minutes. The default of zero keeps the controller enabled until turned off. |
| Excess Export Countdown | Sensor | Time to the optional auto-stop, including while temporarily paused. |
| Dispatch PV Enabled | Switch | Enable (on, default) or disable (off) the inverter's PV coupling during dispatch via register 0x088A; toggling while a dispatch is active writes the register immediately, otherwise it applies on the next dispatch |
| Force Charging Power | Number | Charging power in kW (0–20) |
| Force Charging Duration | Number | Duration in minutes (0–480, step 5) |
| Force Charging Stop at SoC | Number | Stop charging at this SoC % |
| Force Discharging Power | Number | Discharging power in kW (0–20) |
| Force Discharging Duration | Number | Duration in minutes (0–480, step 5) |
| Force Discharging Stop at SoC | Number | Stop discharging at this SoC % (switch auto-stops ~1% above this) |
| Force Export Power | Number | Target grid feed-in rate in kW (0–20); battery discharge is calculated dynamically to achieve this |
| Force Export Duration | Number | Duration in minutes (0–480, step 5) |
| Force Export Stop at SoC | Number | Stop exporting at this SoC % (switch auto-stops ~1% above this) |
| Force Import Power | Number | Target grid import in kW (0–20) |
| Force Import Duration | Number | Duration in minutes (0–480, step 5) |
| Force Import Stop at SoC | Number | Stop importing at this SoC % |
| Dispatch Power | Number | Dispatch power in kW (−20 to +20; negative = charge, positive = discharge/export); defaults to 0 kW |
| Dispatch Duration | Number | Duration in minutes (0–480, step 5) |
| Dispatch Stop at SoC | Number | SoC target % for the generic Dispatch switch |
| Dispatch Mode | Select | Operating mode for the generic Dispatch switch (Battery Only, SoC Control, Load Following, etc.) |
| Charging / Discharging Settings | Select | Enable/disable time period control (Disable / Grid Charging / Discharge Time Control / Both) |
| Inverter AC Limit | Select | Inverter AC output capacity (3–20 kW) - used by Excess Export to avoid overloading the inverter |
| Max Feed to Grid | Number | Grid export limit (% of PV capacity) |
| Charging Period 1 Start Time | Time | hh:mm - writes hour and minute registers independently |
| Charging Period 1 Stop Time | Time | hh:mm |
| Charging Period 2 Start Time | Time | hh:mm |
| Charging Period 2 Stop Time | Time | hh:mm |
| Discharging Period 1 Start Time | Time | hh:mm |
| Discharging Period 1 Stop Time | Time | hh:mm |
| Discharging Period 2 Start Time | Time | hh:mm |
| Discharging Period 2 Stop Time | Time | hh:mm |
| Dispatch Reset | Button | Stop local controllers, send the existing reset once, and verify 0x0880; unresolved failures stop calling scripts |
| Synchronise Date & Time | Button | Sync inverter clock to HA system time |
| Sync Dispatch State | Button | Read 0x0880 directly; clear stopped dispatch controls, preserve live paused controllers and PV/Hold preferences, and never turn dispatch switches on or claim external dispatches |
| Restart PCS | Button | Restart the Power Conversion System |
| Restart EMS | Button | Restart the Energy Management System |
| Reset Energy Totals | Button | **WARNING: clears all lifetime energy counters on the inverter.** Use only if you have intentionally replaced the inverter or need to zero out the totals. |

#### Changing Dispatch Parameters While Running

You can adjust Power, SoC target, or Duration for an active Force Charging, Force Discharging, Force Export, or Force Import session without toggling the switch:

Changing a duration moves the stop time. Power and SoC changes keep the remaining duration. Force Export and Force Import apply power target edits on the next grid update, so several edits within one poll can share one inverter write. Cutoff edits retain the active power setpoint unless the new cutoff calls for a stop. Excess Export duration changes only re-arm its Home Assistant timer. The inverter's existing five-minute watchdog continues to cover loss of Home Assistant control.

The four Hold switches remember their preferences across reloads and restarts. A Hold preference leaves the configured duration in effect. A restored preference does not restart an inverter dispatch.

---

## Network Setup

For reliable Modbus TCP connectivity:

1. Connect the inverter's **LAN port** directly to your router (or via a switch)
2. Set a **DHCP reservation** in your router so the inverter always gets the same IP
3. If your inverter is on Wi-Fi, a **powerline adapter** or **Wi-Fi repeater in bridge mode** works well

The inverter's Modbus TCP port is `502` and the slave ID is `85` by default. These can be verified in the AlphaESS app under **Settings → Communication**.

---

## Troubleshooting

**Integration won't connect**
- Confirm the inverter IP is reachable: try `ping <inverter-ip>` from your HA host
- Check that Modbus TCP is enabled on the inverter (AlphaESS app → Settings → Communication)
- Make sure no firewall is blocking port 502
- AlphaESS inverters only allow **one Modbus TCP connection at a time** - if another app (a second HA instance, a Modbus tool, Alpha2MQTT, etc.) is already connected, HA will be refused. Disconnect the other client and reload the integration

**Entities show unavailable after some time**
- This can happen if the inverter goes into sleep/standby mode at night - it recovers automatically when the inverter wakes up
- Check HA logs for Modbus timeout errors

**Force charging / dispatch not working**
- Only one dispatch mode can be active at a time - activating one switch will deactivate any other active switch
- Dispatch automatically resets after the configured duration expires

---

## Advanced: Writing Registers Directly

The `alphaess_modbus.write_register` action sends one unsigned 16-bit value via FC6 to one loaded AlphaESS inverter. Prefer the integration's entities for normal inverter control.

The action accepts these decimal-address equivalents of the Modbus register map:

- `0x0800` (2048), maximum feed to grid
- `0x084F` through `0x0861` (2127–2145), charge/discharge settings, SOC limits and schedule times
- `0x0880` through `0x088A` (2176–2186), dispatch registers

Use `config_entry_id` to select the inverter. You may omit it when exactly one AlphaESS inverter is loaded. Raw values use the register's own units. An accepted dispatch register write relinquishes this integration's current local dispatch session. Use **Dispatch Reset** or **Sync Dispatch State** for the corresponding recovery procedures.

The dedicated **Synchronise Date & Time** button sets the inverter clock. **Restart PCS**, **Restart EMS** and **Reset Energy Totals** are disabled by default when their entity registry entries are created. Resetting energy totals is irreversible.

---

## Dashboards

The default saved dashboard uses registry-based entity discovery during setup. Renamed entities and multiple inverters are supported. Main includes every enabled setting, and Diagnostics includes every enabled sensor once. Hidden, disabled and restored orphan entities are omitted. The integration-owned default refreshes on setup and entity/device registry changes, even after manual edits. Use a separate copy for permanent customisations. See the [dashboard guide](docs/managed-dashboard.md).

### Static dashboard examples

The beta native dashboard is also available at [`examples/native_dashboard.json`](examples/native_dashboard.json).

Example Lovelace dashboard configurations are included in the [`examples/`](examples/) folder:

| File | Description | Custom cards required |
|------|-------------|----------------------|
| `alphaess_dashboard_pfcp.yaml` | Sections-layout dashboard with live power flow diagram - battery controls, scheduling, dispatch, energy stats, system info | [power-flow-card-plus](https://github.com/flixlix/power-flow-card-plus) |
| `alphaess_dashboard.yaml` | Sections-layout dashboard without custom cards - gauge + glance live view, battery controls, scheduling, dispatch, energy stats, system info | None |
| `power_diagram.yaml` | Power flow chart for today | [ApexCharts Card](https://github.com/RomRider/apexcharts-card) |
| `power_diagram_extended.yaml` | Extended power diagrams - today, yesterday, 3-day, string detail, instant, and hi-res views | [ApexCharts Card](https://github.com/RomRider/apexcharts-card) |

### How to use

1. Install any required custom cards via HACS (see table above):
   - **power-flow-card-plus**: HACS → Frontend → search "Power Flow Card Plus" → Download
   - **ApexCharts Card**: HACS → Frontend → search "ApexCharts Card" → Download
2. In Home Assistant go to **Settings → Dashboards → Add Dashboard**
3. Open the view you want to replace, click the three-dot menu → **Edit in YAML**, and paste the contents of the example file directly (the file starts with `title:` - no extra wrapping needed).

4. Reload the dashboard browser tab after installing any custom cards

> **EV Charger entity:** `alphaess_dashboard_pfcp.yaml` includes `sensor.charger_power_active_import` in the power flow diagram. If you do not have an EV charger, remove the `individual:` block from the `custom:power-flow-card-plus` card.

> All entity IDs follow the pattern `sensor.alphaess_inverter_*`, `switch.alphaess_inverter_*`, etc. (the device name is "AlphaESS Inverter", which Home Assistant uses as the entity ID prefix).

---

## Release history

The download badge counts release asset downloads, including updates and repeat downloads; it does not count unique installations.

See the [GitHub release notes](https://github.com/PlainSeer/ha-alphaess-modbus-tcp/releases) for changes, fixes, acknowledgements and upgrade instructions. The inherited [CHANGELOG.md](CHANGELOG.md) is retained as historical reference.

---

## Credits

This integration is based on the YAML package developed by **Axel Koegler** and documented at [projects.hillviewlodge.ie/alphaess](https://projects.hillviewlodge.ie/alphaess/). All Modbus register mappings are derived from that work and the AlphaESS Modbus register documentation.

Documentation and release notes assisted by [Claude](https://claude.ai) (Anthropic).

---

## License

MIT - see [LICENSE](LICENSE)
