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

"""Snapmaker 2.0 (série A : A150 / A250 / A350) : API HTTP Snapmaker, port 8080.

Première connexion : l'imprimante fournit un jeton qu'il faut valider sur son
écran tactile. Le jeton est ensuite renvoyé à Jeedom qui le conserve dans la
configuration de l'équipement.
"""

import requests

from .base import JSON_HEADERS, CommandError, Machine, SessionLost, flatten, RC_UNSUPPORTED


class Snapmaker2Machine(Machine):
    TYPE = 'snapmaker2'
    DEFAULT_PORT = 8080
    POLL_INTERVAL = 2.0
    SUPPORTED_EXTENSIONS = ('.gcode', '.nc', '.cnc')
    PRINT_TYPES = {'.gcode': '3DP', '.nc': 'Laser', '.cnc': 'CNC'}
    # Valeurs qui changent en permanence : inutile de les remonter à Jeedom.
    IGNORED_KEYS = frozenset(('x', 'y', 'z', 'b', 'offsetX', 'offsetY', 'spindleSpeed', 'workSpeed', 'token'))

    def apply_config(self, config):
        super().apply_config(config)
        token = str(config.get('token') or '')
        if token.lower() == 'none':
            token = ''
        # Le jeton obtenu par le démon fait foi tant que Jeedom ne l'a pas enregistré.
        if token or not getattr(self, 'token', ''):
            self.token = token

    @property
    def api(self):
        return 'http://%s:%s/api/v1' % (self.host, self.port)

    def _get(self, path, timeout=None):
        return requests.get(self.api + path, params={'token': self.token}, headers=JSON_HEADERS,
                            timeout=timeout or self.HTTP_TIMEOUT)

    def _post(self, path, data=None, timeout=None):
        payload = {'token': self.token}
        payload.update(data or {})
        return requests.post(self.api + path, data=payload, headers=JSON_HEADERS, timeout=timeout or self.HTTP_TIMEOUT)

    # ------------------------------------------------------------------
    # Session
    # ------------------------------------------------------------------

    def open_session(self):
        response = requests.post(self.api + '/connect', params={'token': self.token}, headers=JSON_HEADERS,
                                 timeout=self.HTTP_TIMEOUT)
        try:
            info = response.json()
        except ValueError:
            info = {}
        if not isinstance(info, dict):
            info = {}
        new_token = info.pop('token', None)
        # La réponse décrit la machine (headType, hasEnclosure, series...).
        self.publish(flatten(info, self.IGNORED_KEYS))
        if self.token and response.status_code == 200:
            return True
        if not new_token:
            self.log.warning('Connexion refusée par l\'imprimante (code %s)', response.status_code)
            return False
        if self.token:
            self.log.warning('Jeton refusé (code %s) : une nouvelle autorisation est nécessaire', response.status_code)
        return self._wait_authorization(str(new_token))

    def _wait_authorization(self, token):
        """Attend la validation de la connexion sur l'écran de l'imprimante."""
        self.log.info('Validez la connexion sur l\'écran de l\'imprimante')
        self.publish({'statusconnect': '2'})
        while self._session_active():
            try:
                response = requests.get(self.api + '/status', params={'token': token}, headers=JSON_HEADERS,
                                        timeout=self.HTTP_TIMEOUT)
                if response.status_code == 200:
                    self.token = token
                    self.publish_event({'token': token})
                    self.log.info('Connexion autorisée, jeton enregistré')
                    return True
            except requests.RequestException as error:
                self.log.debug('Attente de validation : %s', error)
            self._sleep(1)
        return False

    def close_session(self):
        if self.token:
            self._post('/disconnect')

    def poll(self):
        response = self._get('/status')
        if response.status_code == 204:
            return None
        if response.status_code in (401, 403):
            raise SessionLost('jeton refusé (code %s)' % response.status_code)
        if response.status_code != 200:
            raise RuntimeError('code HTTP %s' % response.status_code)
        status = response.json()
        enclosure = None
        if (status.get('moduleList') or {}).get('enclosure'):
            try:
                answer = self._get('/enclosure')
                if answer.status_code == 200:
                    enclosure = answer.json()
            except (requests.RequestException, ValueError) as error:
                self.log.debug('Lecture du caisson impossible : %s', error)
        return self.normalize(status, enclosure)

    def normalize(self, status, enclosure=None):
        """Convertit la réponse de l'API en {logicalId: valeur}."""
        status = dict(status)
        print_status = status.pop('status', None)
        data = flatten(status, self.IGNORED_KEYS)
        if print_status is not None:
            # "status" (IDLE / RUNNING / PAUSED...) alimente printStatus ; le
            # champ "printStatus" brut de l'API est ignoré dans ce cas.
            data['printStatus'] = print_status
        if 'hasEnclosure' not in data and 'enclosure' in data:
            data['hasEnclosure'] = data['enclosure']
        if isinstance(enclosure, dict):
            data.update(flatten(enclosure, self.IGNORED_KEYS))
        return data

    # ------------------------------------------------------------------
    # Commandes (cmd_<nom> : nom envoyé par Jeedom)
    # ------------------------------------------------------------------

    def _execute_code(self, code):
        return self._post('/execute_code', {'code': code})

    def cmd_settempnozzle(self, value, params):
        tool = params.get('tool')
        if tool:  # tête double extrusion : buse 1 = T0, buse 2 = T1
            return self._execute_code('M104 T%d S%s' % (int(tool) - 1, value))
        return self._post('/override_nozzle_temperature', {'nozzleTemp': value})

    def cmd_settempbed(self, value, params):
        return self._post('/override_bed_temperature', {'heatedBedTemp': value})

    def cmd_setspeed(self, value, params):
        return self._post('/override_work_speed', {'workSpeed': value})

    def cmd_setzoffset(self, value, params):
        return self._post('/override_z_offset', {'zOffset': value})

    def cmd_setlaserpower(self, value, params):
        return self._post('/override_laser_power', {'laserPower': value})

    def cmd_pause(self, value, params):
        return self._post('/pause_print')

    def cmd_resume(self, value, params):
        return self._post('/resume_print')

    def cmd_stop(self, value, params):
        return self._post('/stop_print')

    def cmd_reload(self, value, params):
        return self._post('/filament_load')

    def cmd_unload(self, value, params):
        return self._post('/filament_unload')

    def cmd_setpauseifopen(self, value, params):
        return self._post('/enclosure', {'isDoorEnabled': True})

    def cmd_unsetpauseifopen(self, value, params):
        return self._post('/enclosure', {'isDoorEnabled': False})

    def cmd_setlight(self, value, params):
        return self._post('/enclosure', {'led': value})

    def cmd_setfan(self, value, params):
        return self._post('/enclosure', {'fan': value})

    def cmd_setpurifier(self, value, params):
        return self._post('/air_purifier_switch', {'switch': str(value) not in ('0', 'false', 'False', '')})

    def cmd_unsetpurifier(self, value, params):
        return self._post('/air_purifier_switch', {'switch': False})

    def cmd_setpurifierfan(self, value, params):
        return self._post('/air_purifier_fan_speed', {'fan_speed': value})

    def cmd_execcomande(self, value, params):
        return self._execute_code(value)

    def cmd_switchextruder(self, value, params):
        return self._execute_code('T%s' % value)

    def cmd_sendfile(self, value, params):
        self.check_file(value)
        return self.upload(self.api + '/upload', value, data={'token': self.token})

    def cmd_startprintfile(self, value, params):
        extension = self.check_file(value)
        print_type = self.PRINT_TYPES.get(extension)
        if print_type is None:
            raise CommandError(RC_UNSUPPORTED, 'format non supporté : %s' % extension)
        payload = {'token': self.token, 'type': print_type}
        response = self.upload(self.api + '/prepare_print', value, data=payload)
        if response.status_code != 200:
            return response
        return self._post('/start_print', {'type': print_type})
