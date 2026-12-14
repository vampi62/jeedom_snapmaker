# Snapmaker Plugin

The Snapmaker plugin lets you control one or more Snapmaker printers from Jeedom:

- monitor the printer's status (connection, job in progress, progress, temperatures, modules, etc.);
- store print files on Jeedom, send them to the printer, and start a print job;
- set parameters (temperatures, speed, Z-offset, etc.), move axes, send G-code;
- turn off the printer's power when the job is finished (using a smart plug);
- Resume an interrupted 3D print (Snapmaker 2.0, experimental feature).

## Supported devices

| Type | Models | Communication |
| --- | --- | --- |
| **Snapmaker 2.0 (Series A)** | A150, A250, A350, and T variants; 3D printing modules (1 or 2 nozzles), laser, CNC, enclosure, rotary module | Snapmaker HTTP API, port 8080, token validated on the printer screen |
| **Snapmaker U1 (Klipper)** | U1 (4-head tool changer) | Moonraker API, port 7125 |

Each type has its own commands and widget.

## Prerequisites and Installation

- Jeedom 4.4 or later.
- Dependency: `python3-requests`, automatically installed by Jeedom (**Dependencies** section on the plugin page).
- Jeedom and the printers must be on the same network. A static IP address (reserved DHCP lease) is recommended for each printer.

## Plugin Configuration

**Plugins → Plugin Management → Snapmaker** page:

- **Daemon Port** (12100 by default): the local TCP port used by Jeedom to send commands to the daemon. It must be available. Only one port is used, regardless of the number of printers.
- **Jeedom Upload Cycle** (0.5 s by default): The daemon collects the values from all printers and sends them to Jeedom at this interval.

The daemon restarts automatically when any of these values change.

### A single daemon for all printers

The plugin uses a single daemon (`snapmakerd`). In this daemon, each printer has its own jobs:

- a task involving connecting to the system and querying its status;
- a queue of commands, executed in the order they are received.

A time-consuming operation, such as sending a large file to a printer, occupies only that printer's queue. The other printers continue to be polled and controlled as usual. While a file is being sent, polling of the printer in question also continues.

The daemon sends only the values that have changed to Jeedom, plus a full update every 5 minutes.

## Add a printer

1. On the plugin page, click the **Add** card corresponding to the type of your machine (*Add Snapmaker 2.0* or *Add Snapmaker U1*).
2. Give the device a name.
3. Enter the settings, then save.

> **The machine type is selected during creation and cannot be changed**: the commands and widget depend on it. To use a different machine type, create a new device.

Printer settings:

- **IP Address**: The printer's IP address (or hostname).
- **Token** (Snapmaker 2.0 only): Filled in automatically upon first connection. Clicking the "Clear" button resets it. Then save your settings and reconnect the printer to request a new authorization.

External power supply (optional), if the printer is plugged into a power outlet:

- **Socket status**: socket command (0 or 1) for the socket.
- **"On" command** / **"Off" command**: commands that control the outlet. The "off" command is also used for automatic shutdown.

Duplicating a piece of equipment preserves the machine type but not the token.

## First connection

### Snapmaker 2.0

1. Turn on the printer, then click **Connect** in the widget.
2. The widget displays *Confirm the connection on the printer screen*: accept the request on the touchscreen.
3. The token is saved automatically. Subsequent logins no longer require verification.

If the printer rejects the registered token (after a reset, for example), the plugin automatically requests authorization again.

### Snapmaker U1

The printer's Moonraker API must be accessible on port 7125. Click **Connect**: no validation is required.

## The widget

Three panels, accessible via the icons in the lower-right corner of the widget:

- **Menu**: Printer status and settings, organized into collapsible sections (click on a section title).
- **Files**: files stored on Jeedom.
- **Axes**: Manual movement and G-code console. This panel is available when the printer is connected and idle (including when paused for the U1).

The icon in the upper-right corner of the widget refreshes the list of files.

### Printer Section (shared)

- Connection / disconnection and auto-reconnection.
- Printer status.
- During a job: pause, resume, stop (with confirmation), current file, progress, elapsed time, and remaining time.
- Speed and Z-offset settings. Set the value using **-** / **+** (or enter it), then confirm with the green button.

### Snapmaker 2.0

- **Modules**: mounted unit, enclosure, rotating module, emergency stop button, air purifier.
- **Tool**: Display tailored to the tool currently mounted.
  - 3D Printing: temperatures and settings for the build plate and nozzle (or two nozzles), filament, loading/unloading.
  - Laser: camera, power, focal length, errors.
- **Cabinet** (if present): lighting, ventilation, pause if the port is open, port status.
- **Axes**: X, Y, Z, extruder(s), B-axis if the rotary module is present. For the laser and CNC: power adjustment (10–50%), setting the work origin, and returning to that origin.

### Snapmaker U1

- **Nozzles**: For each of the 4 nozzles (T0 through T3), temperature and setpoint, filament type and color, and an alert if no filament is detected. A button activates the nozzle; the active nozzle is highlighted.
- Platform: temperature and setpoint. Loading/unloading filament (macros `LOAD_FILAMENT` / `UNLOAD_FILAMENT` (firmware).
- **Unit**: temperature, lighting, room fan speed, and unit fan speed.
- Current layer / number of layers during a job.
- A red banner indicates an abnormal condition in Klipper (emergency shutdown, error, etc.).

### Power Supply (shared)

If a smart plug is configured: plug status, **Power On** / **Power Off** buttons. Powering off is disabled while a task is in progress.

## Files

- **Upload a file**: Upload a file to Jeedom (maximum 500 MB). Accepted formats: `.gcode`, `.nc`, `.cnc` (Snapmaker 2.0) and `.gcode` (U1).
- Select a file from the list to view its information, which is read from the file header: estimated duration, number of lines, type, tool, and rotary axis.
- **Start**: Sends the file to the printer and starts the print job. This button is active only if the printer is connected, in standby mode, and if the file corresponds to the mounted tool (Snapmaker 2.0).
- **Send to Printer**: Copies the file to the printer without starting the print job.
- **Download** / **Delete**.

The files are stored in the directory `data/` of the plugin. They are accessible only to users logged in to Jeedom.

### Resuming an Interrupted Print (Snapmaker 2.0, Experimental)

After a disruption (such as a power outage) during 3D printing:

1. Do not touch the printer's axes, so as not to misalign the print.
2. The print job must always be in the list, and the printer must be **disconnected** from Jeedom.
3. Select this file, then click **Resume**.
4. The plugin creates the file `reprise_<nom du fichier>`. This restores the temperatures (while waiting for the printer to heat up), the extrusion settings, and the layer height where printing was interrupted, then resumes printing from the line where it stopped.
5. Connect the printer and open the file `reprise_...`. Keep an eye out for the start of the recovery.

## Auto-Reconnection and Automatic Shutdown

- **Auto-Reconnect**: If enabled, Jeedom will attempt to reconnect every minute as long as the printer is disconnected (printer turned off and then back on, network outage, etc.).
- **Automatic Shutdown** (Power section, during a job): At the end of the job, Jeedom disconnects the printer and then turns it off using the "off" command on the outlet. The option then deactivates automatically.

## Commands

Commands of the *message* action type expect a value in the message field. For scenarios:

- `start` and `sendfile` : file name (as it appears in the list);
- Instructions: The value alone, without units (`210`, `0.05`...).

Certain actions are denied depending on the printer's status, as indicated in the *Condition* column (`IDLE` at rest, `RUNNING` in progress, `PAUSED` (on pause). A rejection is indicated by code 5 in `returnstatus`.

Commands created by an older version retain their names; the names listed below are those of the new devices.

### Common Commands

| Info | Name | Value |
| --- | --- | --- |
| `statusconnect` | Connection status | 0 offline, 1 online, 2 pending approval |
| `printStatus` | Print status | `IDLE`, `RUNNING`, `PAUSED`... |
| `autoconnect` | Auto-reconnect | 0 / 1 |
| `autoshutdown` | Auto Shutdown | 0 / 1 |
| `returnstatus` | Order History | `<commande> : <code>`, see below |
| `filelist` | File List | JSON |
| `fileName` | Current file | text |
| `progress` | Progress | Digital, from 0 to 1 |
| `elapsedTime` | Elapsed time | digital (s) |
| `remainingTime` | Time remaining | digital (s) |
| `estimatedTime` | Estimated duration | digital (s) |
| `heatedBedTemperature` | Tray temperature | digital (°C) |
| `heatedBedTargetTemperature` | Setpoint | digital (°C) |
| `offsetZ` | Z-axis offset | digital (mm) |
| `homed` | Made in | `true` / `false` |
| `led` | Lighting | 0 to 100 |

| Action | Name | Subtype | Condition |
| --- | --- | --- | --- |
| `refresh` | Refresh (file list) | other | |
| `connect` / `disconnect` | Connect / Disconnect | other | |
| `setautoconnect` / `unsetautoconnect` | Enable/Disable Auto-Reconnect | other | |
| `setautoshutdown` / `unsetautoshutdown` | Enable/Disable Auto Shutdown | other | |
| `start` | Start a file | message | if IDLE |
| `sendfile` | Send a file | message | if IDLE |
| `pause` | Pause | other | if RUNNING |
| `resume` | Resume | other | if PAUSED |
| `stop` | Stop | other | except IDLE |
| `reload` / `unload` | Load/unload filament | other | except RUNNING |
| `settempbed` | Set the plateau setpoint | message | |
| `setzoffset` | Adjust Z Offset | message | |
| `setlight` / `unsetlight` | Turn the lights on/off | other | |

### Snapmaker 2.0

| Info | Name | Value |
| --- | --- | --- |
| `headType` | Print head type | 1 3D printing, 2 CNC, 3/4/6/7 laser, 5 3D printing with 2 nozzles |
| `toolHead` | Tool | text |
| `hasEnclosure` | Cabinet included | `true` / `false` |
| `nozzleTemperature` / `nozzleTargetTemperature` | Temperature / nozzle setpoint | digital (°C) |
| `nozzleTemperature1` / `nozzleTargetTemperature1` | Temperature / Nozzle 1 Setpoint | Digital (°C) |
| `nozzleTemperature2` / `nozzleTargetTemperature2` | Temperature / Nozzle 2 Setpoint | Digital (°C) |
| `isFilamentOut` | No filament | `true` / `false` |
| `saveworkSpeed` | Operating speed | digital (%), last setpoint sent |
| `totalLines` / `currentLine` | Number of lines / current line | digital |
| `laserCamera`, `laserPower`, `laserFocalLength`, `laser10WErrorState` | Laser module | text |
| `enclosure`, `rotaryModule`, `emergencyStopButton`, `airPurifier` | Available Modules | `true` / `false` |
| `isEnclosureDoorOpen`, `doorSwitchCount`, `stopIfEnclosureDoorOpen`, `isReady`, `isDoorEnabled` | Box | text |
| `fan` | Duct-type ventilation | 0 / 1 |

| Action | Name | Subtype | Condition |
| --- | --- | --- | --- |
| `execcomande` | Send a G-code command | message | if IDLE |
| `settempnozzle` | Set nozzle setpoint | message | |
| `settempnozzle1` / `settempnozzle2` | Set the setpoint for nozzle 1 / 2 | message | |
| `setspeed` | Adjust operating speed | message | |
| `setfan` / `unsetfan` | Turn ventilation on/off | other | |
| `setpauseifopen` / `unsetpauseifopen` | Enable/disable "port open" pause | other | |

### Snapmaker U1

| Info | Name | Value |
| --- | --- | --- |
| `klipperState` | Klipper print status | `standby`, `printing`, `paused`, `complete`, `cancelled`, `error` |
| `klippyState` | Klipper Status | `ready`, `startup`, `shutdown`, `error` |
| `currentLayer` / `totalLayers` | Current layer / number of layers | digital |
| `activeExtruder` | Active header | digital, 1 through 4 (1 = T0) |
| `nozzleTemperature1` at `4` | Nozzle Temperature 1–4 | Digital (°C) |
| `nozzleTargetTemperature1` at `4` | Setpoint for nozzles 1 through 4 | digital (°C) |
| `filamentType1` at `4` | Filament for heads 1–4 | text (PLA, PETG...) |
| `filamentColor1` at `4` | Filament color for print heads 1 through 4 | `#RRGGBB` |
| `filamentDetected1` at `4` | Filament detected in print heads 1 through 4 | `true` / `false` |
| `chamberTemperature` | Cabinet temperature | digital (°C) |
| `speedFactor` | Speed | digital (%) |
| `fanSpeed` | Room fan | digital (%) |
| `chamberFanSpeed` | Box fan | digital (%) |

| Action | Name | Subtype | Condition |
| --- | --- | --- | --- |
| `execcomande` | Send a G-code command | message | except RUNNING |
| `settempnozzle1` at `4` | Set the setpoint for nozzles 1 through 4 | message | |
| `selecttool` | Select zone (1–4) | message | except RUNNING |
| `setspeed` | Adjust speed (%) | message | |
| `setfanspeed` | Adjust room fan (0–100%) | message | |
| `setchamberfan` | Adjust the cabinet fan (0 to 100%) | message | |

### Return codes (`returnstatus`)

Command `returnstatus` takes the value `<commande> : <code>` after each action. The widget displays a corresponding notification.

| Code | Meaning |
| --- | --- |
| 200 to 299 | Success (HTTP code returned by the printer) |
| 1 | File not found on Jeedom |
| 2 | Unsupported file format or upload rejected |
| 3 | Command not recognized by this printer type |
| 4 | Printer not connected |
| 5 | Command rejected by Jeedom due to the printer's current status |
| 6 | Communication error with the printer |
| Other | Error returned by the printer (HTTP code) |

## Information

- Calibration and firmware updates are not available in the plugin: perform them from the printer's display.
- The laser and CNC can be activated from the Axes panel at up to 50% of their power. For the laser, activate it only when you are near the machine, for a short period of time, and with the appropriate safety precautions in place.
- Snapmaker 2.0: A print will not start if the filament sensor does not detect any filament. If there is a problem with the sensor, the G-code command `M412 S0` turns it off and `M412 S1` turns it back on. If it is turned off, make sure you have enough filament.
- Plugin tested on a Snapmaker 2.0 A350T with the 3D printing, 1.6 W and 20 W laser, CNC, and enclosure modules. Similar models should work.

## Troubleshooting

- **The daemon won't start**: check the log `snapmakerd`.
  - *Network communication issues*: The daemon cannot connect to Jeedom; check Jeedom's network configuration (internal access).
  - Socket error: the daemon's port is already in use; select a different one in the plugin's configuration.
- **The printer won't connect**: Check the IP address and make sure the printer is turned on and accessible from Jeedom (port 8080 for the Snapmaker 2.0, 7125 for the U1). The logs `snapmaker` (Jeedom) and `snapmakerd` (daemon) logs each attempt; set the plugin to *debug* mode for more details.
- **Snapmaker 2.0: The confirmation does not appear on the screen**: Reset the token in the device, save, and then reconnect.

If you have any questions or suggestions, please open an issue on the plugin's GitHub page: https://github.com/vampi62/jeedom_snapmaker or visit the Jeedom Community forum: https://community.jeedom.com/

## For developers

### Code Organization

| Component | Role |
| --- | --- |
| `core/config/machines/common.json` | Commands Common to All Types |
| `core/config/machines/<type>.json` | Defining a type: label, image, widget, file extensions, commands |
| `core/class/snapmaker.class.php` | Equipment: creating commands, daemon, callback, files, widget |
| `core/php/snapmaker.inc.php` | Daemon callback (protected by the API key) |
| `core/ajax/snapmaker.ajax.php` | Files: Send, Delete, Download, Resume |
| `core/template/dashboard/<type>.html` | Widget for a specific machine type |
| `core/template/dashboard/parts/*.html` | Common widget components: JS/CSS foundation, connection, work in progress, power, files, axes, navigation bar |
| `resources/snapmakerd/snapmakerd.py` | Daemon: single socket, message distribution by printer |
| `resources/snapmakerd/machines/<type>.py` | Communication with a specific type of machine |

### Defining Commands (`core/config/machines/*.json`)

Each command is described by `logicalId`, `name` (written `{{Nom}}`, see *Translations*), `type` (`info` / `action`) and `subType`. Optional keywords:

- `unit` ; `visible` (`false` (to hide the command upon creation); `repeatEvent` (repeat identical events);
- `daemon` : command sent to the daemon (method `cmd_<daemon>` (from the Python class);
- `params` : fixed settings passed to the daemon (e.g., `{"tool": 2}`) ; `value` : fixed value (otherwise, the message, slider, or drop-down menu associated with the command);
- `requireStatus` / `forbidStatus` : status (`printStatus`) for which the action is allowed or denied;
- `file` : The value is a filename in the directory `data/` of the printer;
- `storeInfo` : The value sent is also stored in this info command;
- `local` : action handled by Jeedom without the daemon (`refreshFiles`, or `setInfo` with `info` and `value`).

Missing commands are created each time the equipment is saved. The type and subtype of existing commands are updated.

### Add a machine type

1. Create `core/config/machines/<type>.json` (label, image, `widget`, `fileExtensions`, commands).
2. Create the widget `core/template/dashboard/<widget>.html` by piecing together the common fragments (`#part:core#`, `#part:connection#`, `#part:job#`, `#part:power#`, `#part:files#`, `#part:axes#`, `#part:footer#` (last).
3. Create `resources/snapmakerd/machines/<type>.py` : a class that inherits from `Machine` with `TYPE`, `DEFAULT_PORT`, `open_session()`, `poll()` (dict `{logicalId: valeur}`) and methods `cmd_<commande>(value, params)`. Register it in `machines/__init__.py`.

### Translations

The plugin uses Jeedom's translation mechanism: no displayed text is hard-coded.

- PHP: `__('Texte', __FILE__)` ;
- pages, desktop JavaScript, and widget templates: `{{Texte}}` ;
- text used by a widget's JavaScript: placed in a hidden element (`<span data-sm-text="clé">{{Texte}}</span>` in `parts/core.html`) and read with `sm.text('clé')` : a translation containing an apostrophe cannot break the JavaScript;
- definition files `core/config/machines/*.json` : `label`, `description` and `name` are written `{{Texte}}` and translated using the key from their JSON file.

Each template and widget fragment is translated with its own path (`loadWidgetTemplate()`). The files `core/i18n/*.json` are generated by the GitHub translation workflow (push to the branch `beta`) based on these texts: there's nothing to write by hand.

### Protocol between Jeedom and the daemon

- Jeedom to daemon (one JSON line per connection on the local socket):
  - `{"apikey", "cmd": "printer_add", "id", "config": {"type", "name", "host", "token", "autoconnect"}}` : adding or updating a printer;
  - `{"apikey", "cmd": "printer_remove", "id"}` : removing a printer;
  - `{"apikey", "cmd": "<commande>", "id", "value", "params", "config"}` : command for a printer (`connect` and `disconnect` (included).
- Daemon to Jeedom (HTTP callback):
  - `{"daemonStarted": "1"}` at startup: Jeedom then returns the list of active printers;
  - `{"devices": {"<id>": {"<logicalId>": valeur}}}` : values of the "info" commands, or `token` (token generated by the Snapmaker 2.0).
