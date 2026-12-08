# This file is part of Jeedom.
#
# Jeedom is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Jeedom is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Jeedom. If not, see <http://www.gnu.org/licenses/>.

"""Snapmaker U1 : firmware Klipper, piloté via l'API Moonraker (port 7125).

Les noms d'objets Klipper (4 têtes "extruder" à "extruder3", "led cavity_led",
"fan_generic cavity_fan", "temperature_sensor cavity", "print_task_config")
sont ceux du firmware publié par Snapmaker (github.com/Snapmaker/u1-klipper).
Un objet absent est simplement ignoré par Moonraker.
"""

import requests

from .base import RC_UNKNOWN_COMMAND, CommandError, Machine, as_float

EXTRUDERS = ('extruder', 'extruder1', 'extruder2', 'extruder3')
FILAMENT_SENSORS = tuple('filament_switch_sensor e%d_filament_sensor' % index for index in range(len(EXTRUDERS)))
LED = 'led cavity_led'
CHAMBER_FAN = 'fan_generic cavity_fan'
CHAMBER_SENSOR = 'temperature_sensor cavity'

# Etat Klipper (print_stats.state) -> état commun du plugin (printStatus)
PRINT_STATES = {'printing': 'RUNNING', 'paused': 'PAUSED'}


def _query_objects():
    objects = {
        'webhooks': ['state'],
        'print_stats': ['state', 'filename', 'print_duration', 'info'],
        'virtual_sdcard': ['progress'],
        'display_status': ['progress'],
        'toolhead': ['extruder', 'homed_axes'],
        'gcode_move': ['speed_factor', 'homing_origin'],
        'heater_bed': ['temperature', 'target'],
        'fan': ['speed'],
        CHAMBER_FAN: ['speed'],
        CHAMBER_SENSOR: ['temperature'],
        LED: ['color_data'],
        'print_task_config': ['filament_type', 'filament_color_rgba'],
    }
    for name in EXTRUDERS:
        objects[name] = ['temperature', 'target']
    for name in FILAMENT_SENSORS:
        objects[name] = ['filament_detected']
    return objects


def _percent(value):
    return int(round(as_float(value) * 100))


class U1Machine(Machine):
    TYPE = 'u1'
    DEFAULT_PORT = 7125
    POLL_INTERVAL = 2.0
    SUPPORTED_EXTENSIONS = ('.gcode',)
    GCODE_TIMEOUT = 120  # Moonraker ne répond qu'à la fin du G-code (G28, M109...)

    def __init__(self, eq_id, config, com):
        super().__init__(eq_id, config, com)
        self._query = {'objects': _query_objects()}
        self._estimates = {}

    @property
    def base_url(self):
        return 'http://%s:%s' % (self.host, self.port)

    # ------------------------------------------------------------------
    # Session
    # ------------------------------------------------------------------

    def _server_info(self):
        response = requests.get(self.base_url + '/server/info', timeout=self.HTTP_TIMEOUT)
        if response.status_code != 200:
            raise RuntimeError('Moonraker indisponible (code %s)' % response.status_code)
        return response.json().get('result') or {}

    def open_session(self):
        info = self._server_info()
        self._estimates = {}
        self.publish({'klippyState': info.get('klippy_state') or ''})
        return True

    def poll(self):
        response = requests.post(self.base_url + '/printer/objects/query', json=self._query, timeout=self.HTTP_TIMEOUT)
        if response.status_code in (400, 503):
            # Moonraker répond mais Klipper n'est pas prêt (démarrage, arrêt d'urgence...)
            info = self._server_info()
            return {'klippyState': info.get('klippy_state') or 'error', 'printStatus': 'IDLE'}
        if response.status_code != 200:
            raise RuntimeError('code HTTP %s' % response.status_code)
        status = (response.json().get('result') or {}).get('status') or {}
        return self.normalize(status)

    def _estimated_time(self, filename):
        """Durée estimée par le trancheur (métadonnées Moonraker), mise en cache."""
        if not filename:
            return 0
        if filename not in self._estimates:
            estimate = 0
            try:
                response = requests.get(self.base_url + '/server/files/metadata', params={'filename': filename},
                                        timeout=self.HTTP_TIMEOUT)
                if response.status_code == 200:
                    estimate = as_float((response.json().get('result') or {}).get('estimated_time'))
            except (requests.RequestException, ValueError) as error:
                self.log.debug('Métadonnées de %s indisponibles : %s', filename, error)
            self._estimates = {filename: estimate}
        return self._estimates[filename]

    def normalize(self, status):
        """Convertit les objets Klipper en {logicalId: valeur}."""
        data = {}
        webhooks = status.get('webhooks') or {}
        if webhooks.get('state'):
            data['klippyState'] = webhooks['state']

        stats = status.get('print_stats') or {}
        state = stats.get('state') or 'standby'
        data['klipperState'] = state
        data['printStatus'] = PRINT_STATES.get(state, 'IDLE')
        filename = stats.get('filename') or ''
        data['fileName'] = filename
        elapsed = as_float(stats.get('print_duration'))
        progress = as_float((status.get('display_status') or {}).get('progress'))
        if not progress:
            progress = as_float((status.get('virtual_sdcard') or {}).get('progress'))
        estimated = self._estimated_time(filename) if state in ('printing', 'paused') else 0
        if estimated:
            remaining = max(0.0, estimated - elapsed)
        elif progress > 0:
            remaining = elapsed / progress - elapsed
        else:
            remaining = 0.0
        data['progress'] = round(progress, 4)  # fraction 0..1, comme la Snapmaker 2.0
        data['elapsedTime'] = int(elapsed)
        data['remainingTime'] = int(remaining) if state in ('printing', 'paused') else 0
        data['estimatedTime'] = int(estimated)
        info = stats.get('info') or {}
        data['currentLayer'] = info.get('current_layer') or 0
        data['totalLayers'] = info.get('total_layer') or 0

        for index, name in enumerate(EXTRUDERS, start=1):
            extruder = status.get(name) or {}
            if extruder:
                data['nozzleTemperature%d' % index] = round(as_float(extruder.get('temperature')), 1)
                data['nozzleTargetTemperature%d' % index] = round(as_float(extruder.get('target')), 1)
        bed = status.get('heater_bed') or {}
        if bed:
            data['heatedBedTemperature'] = round(as_float(bed.get('temperature')), 1)
            data['heatedBedTargetTemperature'] = round(as_float(bed.get('target')), 1)
        chamber = status.get(CHAMBER_SENSOR) or {}
        if chamber:
            data['chamberTemperature'] = round(as_float(chamber.get('temperature')), 1)

        toolhead = status.get('toolhead') or {}
        if toolhead.get('extruder') in EXTRUDERS:
            data['activeExtruder'] = EXTRUDERS.index(toolhead['extruder']) + 1
        if 'homed_axes' in toolhead:
            homed_axes = toolhead.get('homed_axes') or ''
            data['homed'] = all(axis in homed_axes for axis in 'xyz')
        gcode_move = status.get('gcode_move') or {}
        if gcode_move:
            data['speedFactor'] = _percent(gcode_move.get('speed_factor', 1))
            origin = gcode_move.get('homing_origin') or [0, 0, 0, 0]
            if len(origin) > 2:
                data['offsetZ'] = round(as_float(origin[2]), 3)

        fan = status.get('fan') or {}
        if fan:
            data['fanSpeed'] = _percent(fan.get('speed'))
        chamber_fan = status.get(CHAMBER_FAN) or {}
        if chamber_fan:
            data['chamberFanSpeed'] = _percent(chamber_fan.get('speed'))
        led = status.get(LED) or {}
        if led.get('color_data'):
            data['led'] = _percent(max(max(color) for color in led['color_data']))

        for index, name in enumerate(FILAMENT_SENSORS, start=1):
            sensor = status.get(name) or {}
            if 'filament_detected' in sensor:
                data['filamentDetected%d' % index] = bool(sensor['filament_detected'])
        task = status.get('print_task_config') or {}
        types = task.get('filament_type') or []
        colors = task.get('filament_color_rgba') or []
        for index in range(len(EXTRUDERS)):
            if index < len(types):
                data['filamentType%d' % (index + 1)] = '' if types[index] in (None, 'NONE') else str(types[index])
            if index < len(colors) and colors[index]:
                data['filamentColor%d' % (index + 1)] = '#' + str(colors[index])[:6]
        return data

    # ------------------------------------------------------------------
    # Commandes (cmd_<nom> : nom envoyé par Jeedom)
    # ------------------------------------------------------------------

    def _gcode(self, script, timeout=None):
        return requests.post(self.base_url + '/printer/gcode/script', json={'script': script},
                             timeout=timeout or self.GCODE_TIMEOUT)

    def _heater(self, heater, value):
        return self._gcode('SET_HEATER_TEMPERATURE HEATER=%s TARGET=%s' % (heater, as_float(value)))

    def _upload(self, path):
        return self.upload(self.base_url + '/server/files/upload', path, data={'root': 'gcodes'})

    def cmd_settempnozzle(self, value, params):
        tool = int(params.get('tool') or 1)
        if not 1 <= tool <= len(EXTRUDERS):
            raise CommandError(RC_UNKNOWN_COMMAND, 'tête inconnue : %s' % tool)
        return self._heater(EXTRUDERS[tool - 1], value)

    def cmd_settempbed(self, value, params):
        return self._heater('heater_bed', value)

    def cmd_setspeed(self, value, params):
        return self._gcode('M220 S%d' % int(as_float(value, 100)))

    def cmd_setzoffset(self, value, params):
        return self._gcode('SET_GCODE_OFFSET Z=%s' % as_float(value))

    def cmd_pause(self, value, params):
        return requests.post(self.base_url + '/printer/print/pause', timeout=self.HTTP_TIMEOUT)

    def cmd_resume(self, value, params):
        return requests.post(self.base_url + '/printer/print/resume', timeout=self.HTTP_TIMEOUT)

    def cmd_stop(self, value, params):
        return requests.post(self.base_url + '/printer/print/cancel', timeout=self.HTTP_TIMEOUT)

    def cmd_sendfile(self, value, params):
        self.check_file(value)
        return self._upload(value)

    def cmd_startprintfile(self, value, params):
        self.check_file(value)
        response = self._upload(value)
        if response.status_code not in (200, 201):
            return response
        try:
            body = response.json()
        except ValueError:
            body = {}
        item = (body.get('result') or body).get('item') or {}
        filename = item.get('path') or value.rsplit('/', 1)[-1]
        return requests.post(self.base_url + '/printer/print/start', json={'filename': filename},
                             timeout=self.HTTP_TIMEOUT)

    def cmd_reload(self, value, params):
        return self._gcode('LOAD_FILAMENT')

    def cmd_unload(self, value, params):
        return self._gcode('UNLOAD_FILAMENT')

    def cmd_setlight(self, value, params):
        level = as_float(value)
        if level > 1:  # 0..100 accepté
            level = level / 100
        return self._gcode('SET_LED LED=cavity_led WHITE=%.2f' % min(max(level, 0.0), 1.0))

    def cmd_setfanspeed(self, value, params):
        return self._gcode('M106 S%d' % int(round(min(max(as_float(value), 0.0), 100.0) * 2.55)))

    def cmd_setchamberfan(self, value, params):
        return self._gcode('SET_FAN_SPEED FAN=cavity_fan SPEED=%.2f' % (min(max(as_float(value), 0.0), 100.0) / 100))

    def cmd_selecttool(self, value, params):
        tool = int(as_float(value, 1))
        if not 1 <= tool <= len(EXTRUDERS):
            raise CommandError(RC_UNKNOWN_COMMAND, 'tête inconnue : %s' % value)
        return self._gcode('T%d' % (tool - 1))

    def cmd_execcomande(self, value, params):
        return self._gcode(str(value))
