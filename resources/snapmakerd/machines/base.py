# This file is part of Jeedom.
#
# Jeedom is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
#
# Jeedom is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Jeedom. If not, see <http://www.gnu.org/licenses/>.

"""Socle commun à tous les types de machine.

Chaque imprimante est représentée par une instance de ``Machine`` qui possède
ses propres threads :

* un thread de session : connexion, puis interrogation périodique de l'état ;
* un thread de commandes : exécute une à une les commandes reçues de Jeedom.

Une opération longue (envoi d'un fichier par exemple) ne bloque donc que la
file de commandes de l'imprimante concernée : l'interrogation de cette
imprimante et toutes les autres imprimantes continuent de fonctionner.

Pour ajouter un type de machine, il suffit d'hériter de ``Machine`` et
d'implémenter ``open_session``, ``poll`` et les méthodes ``cmd_<commande>``.
"""

import logging
import os
import queue
import re
import socket
import threading
import time

import requests

LOGGER = logging.getLogger('snapmakerd')

# Codes de retour des commandes, repris par le widget et la documentation.
# Les autres valeurs sont des codes HTTP renvoyés par l'imprimante.
RC_FILE_NOT_FOUND = 1       # fichier introuvable sur Jeedom
RC_UNSUPPORTED = 2          # format de fichier non supporté / envoi refusé
RC_UNKNOWN_COMMAND = 3      # commande inconnue pour ce type de machine
RC_NOT_CONNECTED = 4        # imprimante non connectée
# 5 : commande refusée par Jeedom à cause de l'état de l'imprimante (côté PHP)
RC_COMMUNICATION_ERROR = 6  # erreur de communication avec l'imprimante

FULL_REFRESH_INTERVAL = 300  # secondes entre deux envois complets de l'état
JSON_HEADERS = {'Accept': 'application/json'}

_MISSING = object()
_COMMAND_NAME = re.compile(r'^[a-z0-9_]+$')


class CommandError(Exception):
    """Erreur d'exécution d'une commande, porteuse d'un code de retour."""

    def __init__(self, code, message=''):
        super().__init__(message or str(code))
        self.code = code


class SessionLost(Exception):
    """L'imprimante a mis fin à la session (jeton refusé, déconnexion...)."""


def to_jeedom_value(value):
    """Convertit une valeur Python dans le format attendu par Jeedom."""
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if value is None:
        return ''
    return value


def flatten(data, ignored=()):
    """Aplatit un dictionnaire imbriqué : seules les feuilles sont conservées.

    La clé retenue est le nom de la feuille (c'est le logicalId de la commande
    info Jeedom correspondante). Les listes sont ignorées.
    """
    result = {}
    for key, value in data.items():
        if isinstance(value, dict):
            result.update(flatten(value, ignored))
        elif key not in ignored and not isinstance(value, list):
            result[key] = value
    return result


def as_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class _PrinterLog(logging.LoggerAdapter):
    """Préfixe chaque ligne de log par le nom de l'imprimante."""

    def process(self, msg, kwargs):
        return '[%s] %s' % (self.extra['label'], msg), kwargs


class Machine:
    TYPE = None
    DEFAULT_PORT = None
    POLL_INTERVAL = 2.0          # secondes entre deux interrogations
    MAX_POLL_FAILURES = 3        # échecs consécutifs avant déconnexion
    HTTP_TIMEOUT = 5             # secondes
    TRANSFER_TIMEOUT = (5, 300)  # (connexion, lecture) pour les envois de fichier
    SUPPORTED_EXTENSIONS = ()

    def __init__(self, eq_id, config, com):
        self.eq_id = str(eq_id)
        self.com = com
        self.name = ''
        self.host = ''
        self.port = self.DEFAULT_PORT
        self.log = _PrinterLog(LOGGER, {'label': self.eq_id})
        self.apply_config(config)
        self.connected = False
        self.transfer_in_progress = threading.Event()
        self._published = {}
        self._publish_lock = threading.Lock()
        self._commands = queue.Queue()
        self._stop = threading.Event()
        self._connect_requested = threading.Event()
        self._connect_generation = 0  # incrémenté à chaque demande de connexion
        self._restart_requested = threading.Event()
        self._threads = []

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    def apply_config(self, config):
        """Applique la configuration envoyée par Jeedom (nom, hôte, ...)."""
        self.name = str(config.get('name') or self.name or '')
        self.host = str(config.get('host') or '').strip()
        try:
            self.port = int(config.get('port') or self.DEFAULT_PORT)
        except (TypeError, ValueError):
            self.port = self.DEFAULT_PORT
        self.log.extra['label'] = '%s #%s' % (self.name, self.eq_id) if self.name else '#' + self.eq_id

    def session_signature(self):
        """Paramètres dont la modification impose une reconnexion."""
        return (self.host, self.port)

    def update_config(self, config):
        before = self.session_signature()
        self.apply_config(config)
        if before != self.session_signature() and self._connect_requested.is_set():
            self.log.info('Configuration modifiée : reconnexion')
            self._restart_requested.set()

    # ------------------------------------------------------------------
    # Cycle de vie
    # ------------------------------------------------------------------

    def start(self):
        for target, suffix in ((self._session_loop, 'session'), (self._command_loop, 'commandes')):
            thread = threading.Thread(target=target, name='%s-%s-%s' % (self.TYPE, self.eq_id, suffix), daemon=True)
            thread.start()
            self._threads.append(thread)
        self.log.info('Imprimante %s ajoutée (%s:%s)', self.TYPE, self.host, self.port)

    def stop(self, timeout=5):
        self._stop.set()
        self._commands.put(None)
        deadline = time.monotonic() + timeout
        for thread in self._threads:
            thread.join(max(0.1, deadline - time.monotonic()))
        self.log.info('Imprimante retirée')

    def request_connect(self):
        self._connect_generation += 1
        self._connect_requested.set()

    def request_disconnect(self):
        self._connect_requested.clear()

    def enqueue(self, cmd, value=None, params=None):
        self._commands.put((cmd, value, params or {}))

    # ------------------------------------------------------------------
    # Remontée des informations vers Jeedom
    # ------------------------------------------------------------------

    def publish(self, data, force=False):
        """Transmet à Jeedom les valeurs qui ont changé depuis le dernier envoi.

        Les envois sont regroupés par jeedom_com (un seul appel HTTP par cycle
        pour toutes les imprimantes).
        """
        changes = {}
        with self._publish_lock:
            for key, value in data.items():
                value = to_jeedom_value(value)
                if force or self._published.get(key, _MISSING) != value:
                    self._published[key] = value
                    changes[key] = value
        if changes:
            self.com.add_changes('devices::' + self.eq_id, changes)

    def publish_event(self, data):
        """Envoi immédiat, non regroupé (retour de commande, jeton...)."""
        self.com.send_change_immediate({'devices': {self.eq_id: data}})

    def _reset_published(self):
        with self._publish_lock:
            self._published = {}

    # ------------------------------------------------------------------
    # Session : connexion puis interrogation périodique
    # ------------------------------------------------------------------

    def _session_loop(self):
        while not self._stop.is_set():
            if not self._connect_requested.wait(timeout=1):
                continue
            if self._stop.is_set():
                break
            self._restart_requested.clear()
            generation = self._connect_generation
            try:
                self._run_session()
            except Exception:
                self.log.exception('Erreur inattendue dans la session')
            if not self._restart_requested.is_set() and generation == self._connect_generation:
                # Session terminée (échec ou déconnexion) : on attend une nouvelle
                # demande (bouton "Connecter" ou cron d'auto-reconnexion). Une
                # demande arrivée entre-temps est conservée.
                self._connect_requested.clear()

    def _session_active(self):
        return (self._connect_requested.is_set()
                and not self._stop.is_set()
                and not self._restart_requested.is_set())

    def _sleep(self, seconds):
        """Attente interrompue dès qu'une déconnexion ou un arrêt est demandé."""
        end = time.monotonic() + seconds
        while self._session_active():
            remaining = end - time.monotonic()
            if remaining <= 0:
                return
            self._stop.wait(min(remaining, 0.2))

    def _host_reachable(self, timeout=3):
        if not self.host:
            self.log.warning('Adresse IP non configurée')
            return False
        try:
            with socket.create_connection((self.host, self.port), timeout=timeout):
                return True
        except OSError as error:
            self.log.info('Imprimante injoignable (%s:%s) : %s', self.host, self.port, error)
            return False

    def _run_session(self):
        self._reset_published()
        if not self._host_reachable():
            self.publish({'statusconnect': '0'})
            return
        self.log.info('Connexion à %s:%s', self.host, self.port)
        try:
            opened = self.open_session()
        except Exception as error:
            self.log.warning('Connexion impossible : %s', error)
            opened = False
        if not opened:
            self.publish({'statusconnect': '0'})
            return
        self.connected = True
        self.publish({'statusconnect': '1'})
        self.log.info('Connectée')
        failures = 0
        next_full_refresh = time.monotonic() + FULL_REFRESH_INTERVAL
        try:
            while self._session_active():
                try:
                    data = self.poll()
                    failures = 0
                    if data:
                        force = time.monotonic() >= next_full_refresh
                        if force:
                            next_full_refresh = time.monotonic() + FULL_REFRESH_INTERVAL
                        self.publish(data, force=force)
                except SessionLost as error:
                    self.log.warning('Session terminée par l\'imprimante : %s', error)
                    break
                except Exception as error:
                    if self.transfer_in_progress.is_set():
                        # L'imprimante peut être lente à répondre pendant un transfert.
                        self.log.debug('Interrogation impossible pendant un transfert : %s', error)
                    else:
                        failures += 1
                        self.log.warning('Échec de l\'interrogation (%s/%s) : %s', failures, self.MAX_POLL_FAILURES, error)
                        if failures >= self.MAX_POLL_FAILURES:
                            break
                self._sleep(self.POLL_INTERVAL)
        finally:
            self.connected = False
            try:
                self.close_session()
            except Exception as error:
                self.log.debug('Fermeture de session : %s', error)
            self.publish({'statusconnect': '0'})
            self.log.info('Déconnectée')

    # Méthodes à implémenter par les types de machine -------------------

    def open_session(self):
        """Établit la session. Retourne True si l'imprimante est connectée."""
        raise NotImplementedError

    def poll(self):
        """Retourne un dict {logicalId: valeur} de l'état courant (ou None)."""
        raise NotImplementedError

    def close_session(self):
        """Libère la session côté imprimante (facultatif)."""

    # ------------------------------------------------------------------
    # Commandes
    # ------------------------------------------------------------------

    def _command_loop(self):
        while True:
            item = self._commands.get()
            if item is None or self._stop.is_set():
                break
            cmd, value, params = item
            self._execute(cmd, value, params)

    def _execute(self, cmd, value, params):
        cmd = str(cmd or '')
        handler = getattr(self, 'cmd_' + cmd, None) if _COMMAND_NAME.match(cmd) else None
        if handler is None:
            self.log.warning('Commande inconnue pour ce type de machine : %s', cmd)
            code = RC_UNKNOWN_COMMAND
        elif not self.connected:
            code = RC_NOT_CONNECTED
        else:
            self.log.debug('Commande %s : %s %s', cmd, value, params or '')
            try:
                result = handler(value, params)
                code = result.status_code if isinstance(result, requests.Response) else result
            except CommandError as error:
                code = error.code
                self.log.warning('Commande %s en échec : %s', cmd, error)
            except requests.RequestException as error:
                code = RC_COMMUNICATION_ERROR
                self.log.warning('Commande %s en échec : %s', cmd, error)
            except Exception:
                code = RC_COMMUNICATION_ERROR
                self.log.exception('Commande %s en échec', cmd)
        self.log.debug('Retour de la commande %s : %s', cmd, code)
        self.publish_event({'returnstatus': '%s : %s' % (cmd, code)})

    # Outils pour les commandes -----------------------------------------

    def check_file(self, path):
        """Vérifie qu'un fichier existe et qu'il est supporté ; retourne son extension."""
        if not path or not os.path.isfile(str(path)):
            raise CommandError(RC_FILE_NOT_FOUND, 'fichier introuvable : %s' % path)
        extension = os.path.splitext(str(path))[1].lower()
        if self.SUPPORTED_EXTENSIONS and extension not in self.SUPPORTED_EXTENSIONS:
            raise CommandError(RC_UNSUPPORTED, 'format non supporté : %s' % extension)
        return extension

    def upload(self, url, path, data=None, field='file'):
        """Envoie un fichier en multipart ; seule la file de cette imprimante attend."""
        self.transfer_in_progress.set()
        started = time.monotonic()
        try:
            with open(path, 'rb') as handle:
                response = requests.post(url, data=data or {}, files={field: (os.path.basename(path), handle)},
                                         timeout=self.TRANSFER_TIMEOUT)
            self.log.info('Envoi de %s : code %s en %.1f s', os.path.basename(path), response.status_code,
                          time.monotonic() - started)
            return response
        finally:
            self.transfer_in_progress.clear()
