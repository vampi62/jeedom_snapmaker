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

"""Démon du plugin snapmaker.

Un seul processus et un seul port socket pour toutes les imprimantes.
Chaque imprimante dispose de ses propres threads (voir machines/base.py) :
une opération longue sur une imprimante ne bloque jamais les autres.

Messages reçus de Jeedom (une ligne JSON par connexion sur le socket) :
    {"apikey": "...", "cmd": "printer_add", "id": "12", "config": {...}}
    {"apikey": "...", "cmd": "printer_remove", "id": "12"}
    {"apikey": "...", "cmd": "connect" | "disconnect", "id": "12"}
    {"apikey": "...", "cmd": "<commande>", "id": "12", "value": ..., "params": {...}}

Messages envoyés à Jeedom (core/php/snapmaker.inc.php) :
    {"daemonStarted": "1"}                       -> Jeedom renvoie la liste des imprimantes
    {"devices": {"12": {"<logicalId>": valeur}}} -> mise à jour des commandes info
"""

import argparse
import json
import logging
import os
import queue
import signal
import sys
import threading
import time
import traceback

try:
    from jeedom.jeedom import JEEDOM_SOCKET_MESSAGE, jeedom_com, jeedom_socket, jeedom_utils
except ImportError as error:
    print('Error: importing module jeedom.jeedom ' + str(error))
    sys.exit(1)

from machines import MACHINE_CLASSES

LOG_FORMAT = '[%(asctime)s][%(levelname)s] : %(message)s'


class Daemon:
    def __init__(self, args):
        self.apikey = args.apikey or ''
        self.callback = args.callback or ''
        self.cycle = float(args.cycle or 0.5)
        self.socket_port = int(args.socketport)
        self.socket_host = 'localhost'
        self.pidfile = args.pid or '/tmp/snapmakerd.pid'
        self.machines = {}
        self.lock = threading.Lock()
        self.com = None
        self.socket = None
        self.stopping = threading.Event()

    # ------------------------------------------------------------------
    # Démarrage / arrêt
    # ------------------------------------------------------------------

    def run(self):
        jeedom_utils.write_pid(str(self.pidfile))
        self.com = jeedom_com(apikey=self.apikey, url=self.callback, cycle=self.cycle)
        if not self.com.test():
            logging.error('Network communication issues. Please fix your Jeedom network configuration.')
            self.shutdown(1)
        self.socket = jeedom_socket(port=self.socket_port, address=self.socket_host)
        self.socket.open()
        threading.Thread(target=self._dispatch_loop, name='dispatch', daemon=True).start()
        logging.info('Démon prêt, écoute sur %s:%s', self.socket_host, self.socket_port)
        # Jeedom répond en envoyant la configuration de chaque imprimante active.
        self.com.send_change_immediate({'daemonStarted': '1'})
        while not self.stopping.is_set():
            time.sleep(0.5)

    def shutdown(self, code=0):
        if self.stopping.is_set():
            return
        self.stopping.set()
        logging.info('Arrêt du démon')
        with self.lock:
            machines = list(self.machines.values())
            self.machines = {}
        threads = [threading.Thread(target=machine.stop, kwargs={'timeout': 4}) for machine in machines]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(5)
        if machines and self.com is not None:
            try:
                # Envoi synchrone : le processus s'arrête juste après.
                self.com.thread_change({'devices': {m.eq_id: {'statusconnect': '0'} for m in machines}})
            except Exception as error:
                logging.debug('Impossible de notifier Jeedom : %s', error)
        try:
            os.remove(self.pidfile)
        except OSError:
            pass
        try:
            if self.socket is not None:
                self.socket.close()
        except Exception:
            pass
        logging.info('Exit %s', code)
        sys.stdout.flush()
        os._exit(code)

    # ------------------------------------------------------------------
    # Messages reçus de Jeedom
    # ------------------------------------------------------------------

    def _dispatch_loop(self):
        while not self.stopping.is_set():
            try:
                raw = JEEDOM_SOCKET_MESSAGE.get(timeout=1)
            except queue.Empty:
                continue
            try:
                self.handle_message(raw)
            except Exception:
                logging.error('Erreur de traitement du message %s\n%s', raw, traceback.format_exc())

    def handle_message(self, raw):
        message = json.loads(raw)
        if not isinstance(message, dict) or message.get('apikey') != self.apikey:
            logging.error('Message refusé (apikey invalide)')
            return
        cmd = str(message.get('cmd') or '')
        eq_id = str(message.get('id') or '')
        logging.debug('Message reçu : cmd=%s id=%s', cmd, eq_id)
        if cmd == 'printer_add':
            self.add_or_update(eq_id, message.get('config') or {})
            return
        if cmd == 'printer_remove':
            self.remove(eq_id)
            return
        machine = self.machines.get(eq_id)
        if machine is None and isinstance(message.get('config'), dict):
            # Imprimante inconnue (synchronisation perdue) : la commande porte sa configuration.
            machine = self.add_or_update(eq_id, message['config'])
        if machine is None:
            logging.warning('Commande %s pour une imprimante inconnue (id %s)', cmd, eq_id)
            return
        if cmd == 'connect':
            machine.request_connect()
        elif cmd == 'disconnect':
            machine.request_disconnect()
        else:
            machine.enqueue(cmd, message.get('value'), message.get('params'))

    def add_or_update(self, eq_id, config):
        machine_type = config.get('type')
        machine_class = MACHINE_CLASSES.get(machine_type)
        if not eq_id or machine_class is None:
            logging.error('Imprimante %s ignorée : type de machine inconnu (%s)', eq_id, machine_type)
            return None
        previous = None
        with self.lock:
            machine = self.machines.get(eq_id)
            if machine is not None and machine.TYPE != machine_type:
                previous = self.machines.pop(eq_id)
                machine = None
            created = machine is None
            if created:
                machine = machine_class(eq_id, config, self.com)
                self.machines[eq_id] = machine
        if previous is not None:
            previous.stop()
        if created:
            machine.start()
            machine.publish({'statusconnect': '0'}, force=True)
            if config.get('autoconnect'):
                machine.request_connect()
        else:
            machine.update_config(config)
        return machine

    def remove(self, eq_id):
        with self.lock:
            machine = self.machines.pop(eq_id, None)
        if machine is not None:
            machine.stop()


def main():
    parser = argparse.ArgumentParser(description='Démon du plugin Jeedom snapmaker')
    parser.add_argument('--loglevel', help='Niveau de log', type=str, default='error')
    parser.add_argument('--socketport', help='Port du socket du démon', type=int, required=True)
    parser.add_argument('--callback', help='URL de callback Jeedom', type=str, required=True)
    parser.add_argument('--apikey', help='Clé API du plugin', type=str, required=True)
    parser.add_argument('--cycle', help='Cycle d\'envoi vers Jeedom (s)', type=float, default=0.5)
    parser.add_argument('--pid', help='Fichier PID', type=str, required=True)
    args = parser.parse_args()

    logging.basicConfig(level=jeedom_utils.convert_log_level(args.loglevel), format=LOG_FORMAT,
                        datefmt='%Y-%m-%d %H:%M:%S')
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.info('Démarrage du démon snapmakerd')
    logging.info('Log level : %s', args.loglevel)
    logging.info('Socket port : %s', args.socketport)
    logging.info('Callback : %s', args.callback)
    logging.info('Cycle : %s', args.cycle)
    logging.info('PID file : %s', args.pid)
    logging.info('Types de machine : %s', ', '.join(sorted(MACHINE_CLASSES)))

    daemon = Daemon(args)

    def handler(signum=None, frame=None):
        logging.debug('Signal %s reçu', signum)
        daemon.shutdown()

    signal.signal(signal.SIGINT, handler)
    signal.signal(signal.SIGTERM, handler)
    try:
        daemon.run()
    except Exception as error:
        logging.error('Erreur fatale : %s', error)
        logging.info(traceback.format_exc())
        daemon.shutdown(1)


if __name__ == '__main__':
    main()
