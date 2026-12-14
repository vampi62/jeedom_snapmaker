# Snapmaker plugin changelog

>**IMPORTANT**
>
>If there is no information about the update, it means that the update only involves documentation, translations, or text.

# 12/08/2026 (beta)

>**IMPORTANT**
>
>The daemon port can now be configured in the plugin settings (a single port for all printers). The update automatically uses the port of the first printer. Be sure to restart the dependencies if Jeedom prompts you to do so.

- A single daemon for all printers: each printer has its own command queue, so sending a large file no longer blocks other printers or prevents queries to the printer in question
- port and daemon cycle in the plugin configuration (rather than per device), automatic daemon restart when they change
- machine type selected during creation (one "Add" button per type) and cannot be changed afterward
- one widget per machine type (Snapmaker 2.0 / Snapmaker U1) built from common fragments
- Full support for the Snapmaker U1: 4 print heads (temperatures, setpoints, filament, active head), build chamber (light, fans, temperature), layers, Klipper status
- commands described in type definition files (core/config/machines), temperatures and times as numeric commands with units
- The daemon now only reports modified values
- Correction: The daemon's callback was blocked by the .htaccess file in core/php
- Correction: Multiple Snapmaker widgets on the same page (file sent to the wrong printer)
- Correction: Disabling the "door open" pause, external power supply command selectors, equipment images
- Correction: Resume printing (dual nozzle; wait for the nozzle to heat up before resuming)
- Security: Files are no longer accessible without being logged into Jeedom; filenames are validated (relative paths are no longer allowed)
- Confirmation before stopping a task or deleting a file
- Dependencies: Only python3-requests is required (handled by Jeedom); Jeedom 4.4 or later is required
- translations: all text goes through the Jeedom mechanism, including command names and device types in the definition files (translated using their JSON file key)

# 01/09/2024
- Remove the latest jQuery commands and replace them with JavaScript commands
- automatic translation available in 6 languages (fr_FR, en_US, es_ES, de_DE, it_IT, pt_PT)

# 20/04/2024
Removal of most jQuery commands and their replacement with JavaScript commands

# 19/01/2024

- Generic type to apply to commands for mobile apps
- Action-type commands that require a parameter are now message-type commands (start, sendfile, settemp, setspeed, setzoffset) for scenarios
    - For the start and sendfile commands, enter the name of the file you want to send
    - For the settemp, setspeed, and setzoffset commands, send the value you want to apply (no °C or mm—just the number)

# 06/01/2024

- Added commands for the 3D printing module with two extruders
- Added command support for laser engraving modules (tested with the 1600mW module); the 20W module is not properly recognized by the Snapmaker API
- Removing cron job 30
- The default image for files and the widget no longer causes issues with files from slicers other than Luban

# 06/09/2023

- Command Return Notification
- Displaying a message while a file is being uploaded to the printer

# 30/08/2023

- Button to create a resume file if printing was interrupted (in the file list, select the file you are printing) (! Do not perform a home move or move the print job off the build plate)

# 26/08/2023

- If you have configured the power settings on your machine, you can set the printer to turn off once its job is complete.
- Configure the "workorigin" for the CNC and laser modules
- Automatic selection of the port used by the daemon for each Snapmaker

# 23/08/2023

- Load NC and CNC files into the plugin
- Add information about the selected files (processing time, whether it is a rotary module, machine type, tool type)
- Button lock if the printer is not connected
- The Start button is disabled if the selected file is not compatible with the machine (type of tool, type of machine, rotary module)

# 20/08/2023

- plugin release
