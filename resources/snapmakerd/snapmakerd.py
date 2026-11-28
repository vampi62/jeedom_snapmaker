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

import shared
import logging
import sys
import os
import time
import traceback
import signal
import json
import argparse
import time
import requests
from requests.exceptions import ConnectTimeout
import subprocess

try:
	from jeedom.jeedom import *
except ImportError as e:
	print("Error: importing module jeedom.jeedom " + str(e))
	sys.exit(1)

MOONRAKER_PORT = 7125

def ping(host):
    is_up = False
    with open(os.devnull, 'w') as DEVNULL:
        try:
            response = subprocess.check_call(['ping', '-c', '1', host],stdout=DEVNULL,stderr=DEVNULL)
            is_up = True
        except subprocess.CalledProcessError:
            response = None
            is_up = False
    return is_up

# ---------------------------------------------------------------------------
# A200-300 : API Snapmaker propriétaire (port 8080)
# ---------------------------------------------------------------------------

def a200_handle_command(message, headers):
	"""Traite une commande pour les machines A200-300 via l'API Snapmaker."""
	printerreturnjson = {}
	printerreturn = None
	payload = {}
	base = 'http://' + shared.printer + ':8080/api/v1'

	if message['cmd'] == 'settempnozzle':
		payload = {'token': shared.token, "nozzleTemp": message['value']}
		printerreturn = requests.request("POST", base + '/override_nozzle_temperature', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'settempbed':
		payload = {'token': shared.token, "heatedBedTemp": message['value']}
		printerreturn = requests.request("POST", base + '/override_bed_temperature', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setspeed':
		payload = {'token': shared.token, "workSpeed": message['value']}
		printerreturn = requests.request("POST", base + '/override_work_speed', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setzoffset':
		payload = {'token': shared.token, "zOffset": message['value']}
		printerreturn = requests.request("POST", base + '/override_z_offset', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'pause':
		payload = {'token': shared.token}
		printerreturn = requests.request("POST", base + '/pause_print', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'startprintfile':
		filename = message['value']
		filenotsupported = False
		if filename[-6:] == ".gcode":
			payload = {'token': shared.token, 'type': '3DP'}
		elif filename[-3:] == ".nc":
			payload = {'token': shared.token, 'type': 'Laser'}
		elif filename[-4:] == ".cnc":
			payload = {'token': shared.token, 'type': 'CNC'}
		else:
			printerreturnjson['returnstatus'] = message['cmd'] + " : 2"  # format non supporté
			filenotsupported = True
		if not filenotsupported:
			if os.path.isfile(filename):
				file = open(filename, 'rb')
				printerreturn = requests.request("POST", base + '/prepare_print', data=payload, files={'file': (filename, file)}, timeout=180)
				logging.debug("code : " + str(printerreturn.status_code))
				if printerreturn.status_code == 200:
					printerreturn = requests.request("POST", base + '/start_print', headers=headers, data=payload, timeout=5)
			else:
				printerreturnjson['returnstatus'] = message['cmd'] + " : 1"  # fichier introuvable
	elif message['cmd'] == 'sendfile':
		filename = message['value']
		payload = {'token': shared.token}
		if os.path.isfile(filename):
			file = open(filename, 'rb')
			printerreturn = requests.request("POST", base + '/upload', data=payload, files={'file': (filename, file)}, timeout=180)
			logging.debug("code : " + str(printerreturn.status_code))
		else:
			printerreturnjson['returnstatus'] = message['cmd'] + " : 1"  # fichier introuvable
	elif message['cmd'] == 'printfile':
		printerreturn = requests.request("GET", base + '/print_file?token=' + shared.token, headers=headers, timeout=5)
	elif message['cmd'] == 'stop':
		payload = {'token': shared.token}
		printerreturn = requests.request("POST", base + '/stop_print', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'resume':
		payload = {'token': shared.token}
		printerreturn = requests.request("POST", base + '/resume_print', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'reload':
		payload = {'token': shared.token}
		printerreturn = requests.request("POST", base + '/filament_load', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'unload':
		payload = {'token': shared.token}
		printerreturn = requests.request("POST", base + '/filament_unload', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setpauseifopen':
		payload = {'token': shared.token, "isDoorEnabled": message['value']}
		printerreturn = requests.request("POST", base + '/enclosure', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setlight':
		payload = {'token': shared.token, "led": message['value']}
		printerreturn = requests.request("POST", base + '/enclosure', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setfan':
		payload = {'token': shared.token, "fan": message['value']}
		printerreturn = requests.request("POST", base + '/enclosure', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'execcomande':
		payload = {'token': shared.token, "code": message['value']}
		printerreturn = requests.request("POST", base + '/execute_code', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'activeextruder':
		printerreturn = requests.request("GET", base + '/active_extruder?token=' + shared.token, headers=headers, timeout=5)
	elif message['cmd'] == 'switchextruder':
		payload = {'token': shared.token, "code": "T" + message['value']}
		printerreturn = requests.request("POST", base + '/execute_code', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setlaserpower':
		payload = {'token': shared.token, "laserPower": message['value']}
		printerreturn = requests.request("POST", base + '/override_laser_power', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setpurifier':
		payload = {'token': shared.token, "switch": message['value']}
		printerreturn = requests.request("POST", base + '/air_purifier_switch', headers=headers, data=payload, timeout=5)
	elif message['cmd'] == 'setpurifierfan':
		payload = {'token': shared.token, "fan_speed": message['value']}
		printerreturn = requests.request("POST", base + '/air_purifier_fan_speed', headers=headers, data=payload, timeout=5)

	if printerreturn is not None and isinstance(printerreturn, requests.Response):
		printerreturnjson['returnstatus'] = message['cmd'] + " : " + str(printerreturn.status_code)
	elif 'returnstatus' not in printerreturnjson:
		printerreturnjson['returnstatus'] = message['cmd'] + " : 3"  # commande inconnue
	return printerreturnjson


def a200_printer_connexion(name):
	"""Boucle de connexion et de polling pour les machines A200-300."""
	payload = {}
	headers = {'Accept': 'application/json'}
	base = 'http://' + shared.printer + ':8080/api/v1'
	while 1:
		time.sleep(1)
		if shared.connect_to_printer:
			if ping(shared.printer):
				try:
					printerconnecthttp = requests.request("POST", base + '/connect?token=' + shared.token, headers=headers, data=payload, timeout=5)
					printerconnectjson = json.loads(printerconnecthttp.text)
					if printerconnecthttp.status_code == 200:
						printerconnectjson['statusconnect'] = "1"
						shared.printerconnected = True
					else:
						printerconnectjson['statusconnect'] = "0"
						shared.printerconnected = False
					if shared.token == "":  # première connexion : pas encore de token
						printerconnectjson['statusconnect'] = "2"
						temptoken = printerconnectjson["token"]
						printerconnectjson['token'] = None
						sendToJeedom(printerconnectjson)
						connexioninit = False
						while shared.connect_to_printer and (not connexioninit):
							printerstatushttp = requests.request("GET", base + '/status?token=' + temptoken, headers=headers, data=payload, timeout=5)
							logging.debug("code : " + str(printerstatushttp.status_code))
							if printerstatushttp.status_code == 200:
								printerstatusjson = json.loads(printerstatushttp.text)
								printerstatusjson['token'] = temptoken
								printerstatusjson['statusconnect'] = "1"
								shared.token = temptoken
								sendToJeedom(printerstatusjson)
								connexioninit = True
							time.sleep(1)
						if not connexioninit:
							shared.printerconnected = False
					else:
						sendToJeedom(printerconnectjson)
					while shared.printerconnected:
						time.sleep(0.3)
						printerstatushttp = requests.request("GET", base + '/status?token=' + shared.token, headers=headers, data=payload, timeout=5)
						logging.debug("code : " + str(printerstatushttp.status_code))
						if printerstatushttp.status_code != 204:
							printerstatusjson = json.loads(printerstatushttp.text)
							time.sleep(1.1)
							if printerstatusjson['moduleList']["enclosure"]:
								printerenclosurehttp = requests.request("GET", base + '/enclosure?token=' + shared.token, headers=headers, data=payload, timeout=5)
								printerstatusjson["enclosure"] = json.loads(printerenclosurehttp.text)
							time.sleep(0.8)
							sendToJeedom(printerstatusjson)
						else:
							time.sleep(0.8)
						if (printerstatushttp.status_code != 200 and printerstatushttp.status_code != 204) or not shared.connect_to_printer:
							payload2 = {'token': shared.token}
							requests.request("POST", base + '/disconnect', headers=headers, data=payload2, timeout=5)
							shared.printerconnected = False
				except ConnectTimeout:
					shared.printerconnected = False
					logging.error('Printer connexion timeout')
				except Exception as e:
					logging.error('Send command to demon error : ')
					logging.error('Send command to demon error : ' + str(e))
			shared.connect_to_printer = False
			sendToJeedom({'statusconnect': '0'})


# ---------------------------------------------------------------------------
# U1 / Clipper : API Moonraker / Klipper (port 7125)
# ---------------------------------------------------------------------------

def _u1_klipper_state_to_jeedom(klipper_state):
	"""Convertit un état Klipper en état Jeedom."""
	if klipper_state == 'printing':
		return 'RUNNING'
	elif klipper_state == 'paused':
		return 'PAUSED'
	else:
		return 'IDLE'


def _u1_gcode(base_url, script, timeout=10):
	"""Envoie un script GCode via Moonraker."""
	return requests.request(
		"POST",
		base_url + '/printer/gcode/script',
		json={"script": script},
		timeout=timeout
	)


def u1_handle_command(message, headers):
	"""Traite une commande pour les machines U1/Clipper via l'API Moonraker."""
	printerreturnjson = {}
	printerreturn = None
	base_url = 'http://' + shared.printer + ':' + str(MOONRAKER_PORT)

	if message['cmd'] == 'settempnozzle':
		printerreturn = _u1_gcode(base_url, 'SET_HEATER_TEMPERATURE HEATER=extruder TARGET=' + str(message['value']))
	elif message['cmd'] == 'settempbed':
		printerreturn = _u1_gcode(base_url, 'SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=' + str(message['value']))
	elif message['cmd'] == 'setspeed':
		printerreturn = _u1_gcode(base_url, 'M220 S' + str(message['value']))
	elif message['cmd'] == 'setzoffset':
		printerreturn = _u1_gcode(base_url, 'SET_GCODE_OFFSET Z=' + str(message['value']))
	elif message['cmd'] == 'pause':
		printerreturn = requests.request("POST", base_url + '/printer/print/pause', timeout=5)
	elif message['cmd'] == 'stop':
		printerreturn = requests.request("POST", base_url + '/printer/print/cancel', timeout=5)
	elif message['cmd'] == 'resume':
		printerreturn = requests.request("POST", base_url + '/printer/print/resume', timeout=5)
	elif message['cmd'] == 'startprintfile':
		filename = message['value']
		if not os.path.isfile(filename):
			printerreturnjson['returnstatus'] = message['cmd'] + " : 1"  # fichier introuvable
		else:
			basename = os.path.basename(filename)
			with open(filename, 'rb') as file:
				upload = requests.request(
					"POST",
					base_url + '/server/files/upload',
					files={'file': (basename, file)},
					data={'root': 'gcodes'},
					timeout=180
				)
			logging.debug("upload code : " + str(upload.status_code))
			if upload.status_code == 201:
				printerreturn = requests.request(
					"POST",
					base_url + '/printer/print/start',
					json={"filename": basename},
					timeout=10
				)
			else:
				printerreturnjson['returnstatus'] = message['cmd'] + " : 2"  # échec upload
	elif message['cmd'] == 'sendfile':
		filename = message['value']
		if not os.path.isfile(filename):
			printerreturnjson['returnstatus'] = message['cmd'] + " : 1"  # fichier introuvable
		else:
			basename = os.path.basename(filename)
			with open(filename, 'rb') as file:
				printerreturn = requests.request(
					"POST",
					base_url + '/server/files/upload',
					files={'file': (basename, file)},
					data={'root': 'gcodes'},
					timeout=180
				)
			logging.debug("upload code : " + str(printerreturn.status_code))
	elif message['cmd'] == 'printfile':
		# Liste les fichiers GCode disponibles sur la machine
		printerreturn = requests.request("GET", base_url + '/server/files/list?root=gcodes', timeout=5)
	elif message['cmd'] == 'reload':
		printerreturn = _u1_gcode(base_url, 'LOAD_FILAMENT')
	elif message['cmd'] == 'unload':
		printerreturn = _u1_gcode(base_url, 'UNLOAD_FILAMENT')
	elif message['cmd'] == 'setlight':
		# Valeur attendue : 0 ou 1
		brightness = '1.0' if str(message['value']) == '1' else '0.0'
		printerreturn = _u1_gcode(base_url, 'SET_LED LED=case_light RED=' + brightness + ' GREEN=' + brightness + ' BLUE=' + brightness)
	elif message['cmd'] == 'setfan':
		# Valeur attendue : 0-100
		fan_speed = int(float(str(message['value'])) * 255 / 100)
		printerreturn = _u1_gcode(base_url, 'M106 S' + str(fan_speed))
	elif message['cmd'] == 'execcomande':
		printerreturn = _u1_gcode(base_url, str(message['value']))

	if printerreturn is not None and isinstance(printerreturn, requests.Response):
		printerreturnjson['returnstatus'] = message['cmd'] + " : " + str(printerreturn.status_code)
	elif 'returnstatus' not in printerreturnjson:
		printerreturnjson['returnstatus'] = message['cmd'] + " : 3"  # commande inconnue / non supportée
	return printerreturnjson


def u1_printer_connexion(name):
	"""Boucle de connexion et de polling pour les machines U1/Clipper via Moonraker."""
	base_url = 'http://' + shared.printer + ':' + str(MOONRAKER_PORT)
	query = (
		base_url + '/printer/objects/query'
		'?print_stats&extruder&heater_bed&display_status'
	)
	while 1:
		time.sleep(1)
		if shared.connect_to_printer:
			if ping(shared.printer):
				try:
					# Vérification de la disponibilité de Moonraker
					infohttp = requests.request("GET", base_url + '/server/info', timeout=5)
					if infohttp.status_code == 200:
						shared.printerconnected = True
						sendToJeedom({'statusconnect': '1'})
						logging.info('U1/Clipper connecté via Moonraker')

						while shared.printerconnected and shared.connect_to_printer:
							time.sleep(2)
							try:
								statushttp = requests.request("GET", query, timeout=5)
								logging.debug("Moonraker status code : " + str(statushttp.status_code))
								if statushttp.status_code == 200:
									status_data = json.loads(statushttp.text).get('result', {}).get('status', {})

									jeedom_data = {}

									# --- État d'impression ---
									print_stats = status_data.get('print_stats', {})
									klipper_state = print_stats.get('state', 'standby')
									jeedom_data['printStatus'] = _u1_klipper_state_to_jeedom(klipper_state)
									jeedom_data['fileName'] = print_stats.get('filename', '')

									print_duration = print_stats.get('print_duration', 0)
									total_duration = print_stats.get('total_duration', 0)
									jeedom_data['elapsedTime'] = str(int(print_duration))
									if total_duration > 0:
										remaining = max(0, total_duration - print_duration)
										jeedom_data['remainingTime'] = str(int(remaining))
										progress = (print_duration / total_duration) * 100
										jeedom_data['progress'] = str(round(progress, 2))
									else:
										jeedom_data['remainingTime'] = '0'
										jeedom_data['progress'] = '0'

									# --- Températures extrudeur ---
									extruder = status_data.get('extruder', {})
									jeedom_data['nozzleTemperature'] = str(round(extruder.get('temperature', 0), 1))
									jeedom_data['nozzleTargetTemperature'] = str(round(extruder.get('target', 0), 1))

									# --- Température plateau ---
									heater_bed = status_data.get('heater_bed', {})
									jeedom_data['heatedBedTemperature'] = str(round(heater_bed.get('temperature', 0), 1))
									jeedom_data['heatedBedTargetTemperature'] = str(round(heater_bed.get('target', 0), 1))

									sendToJeedom(jeedom_data)
								else:
									shared.printerconnected = False
							except ConnectTimeout:
								shared.printerconnected = False
								logging.error('U1/Clipper polling timeout')
							except Exception as e:
								logging.error('U1/Clipper polling error : ' + str(e))
								shared.printerconnected = False
					else:
						shared.printerconnected = False
						logging.warning('Moonraker indisponible, code : ' + str(infohttp.status_code))
				except ConnectTimeout:
					shared.printerconnected = False
					logging.error('U1/Clipper connexion timeout')
				except Exception as e:
					logging.error('U1/Clipper connexion error : ' + str(e))
					shared.printerconnected = False
			shared.connect_to_printer = False
			sendToJeedom({'statusconnect': '0'})


# ---------------------------------------------------------------------------
# Dispatch principal
# ---------------------------------------------------------------------------

def read_socket(name):
	global JEEDOM_SOCKET_MESSAGE
	while 1:
		if not JEEDOM_SOCKET_MESSAGE.empty():
			logging.debug("Message received in socket JEEDOM_SOCKET_MESSAGE")
			message = json.loads(JEEDOM_SOCKET_MESSAGE.get())
			if message['apikey'] != shared.apikey:
				logging.error("Invalid apikey from socket : " + str(message))
				return
			try:
				headers = {'Accept': 'application/json'}
				printerreturnjson = {}
				if message['cmd'] == 'connect':
					shared.connect_to_printer = True
				elif message['cmd'] == 'disconnect':
					shared.connect_to_printer = False
				elif shared.printerconnected:
					if shared.typemachine == 'U1(clipper)':
						printerreturnjson = u1_handle_command(message, headers)
					else:
						printerreturnjson = a200_handle_command(message, headers)
				else:
					if message['cmd'] == 'updateip':  # mise à jour de l'ip que si non connecté
						shared.printer = message['value']
					else:
						printerreturnjson['returnstatus'] = message['cmd'] + " : 4"  # imprimante non connectée
				sendToJeedom(printerreturnjson)
			except ConnectTimeout:
				shared.printerconnected = False
				logging.error('Printer connexion timeout')
			except Exception as e:
				logging.error('Send command to demon error : ' + str(e))
		time.sleep(shared.cycle)

def printer_connexion(name):
	if shared.typemachine == 'U1(clipper)':
		u1_printer_connexion(name)
	else:
		a200_printer_connexion(name)

def sendToJeedom(message):
	message['apikey'] = shared.apikey
	message['device'] = shared.device
	shared.JEEDOM_COM.send_change_immediate(message)


def listen():
	jeedom_socket.open()
	logging.info("Start listening...")
	sendToJeedom({'statusconnect':'0'})
	threading.Thread(target=read_socket, args=('socket',)).start()
	logging.debug('Read Socket Thread Launched')
	threading.Thread(target=printer_connexion, args=('socket',)).start()
	logging.debug('Printer Connexion Thread Launched')


# ----------------------------------------------------------------------------

def handler(signum=None, frame=None):
	logging.debug("Signal %i caught, exiting..." % int(signum))
	shutdown()

def shutdown():
	logging.debug("Shutdown")
	logging.debug("Removing PID file " + str(shared.pidfile))
	sendToJeedom({'statusconnect':'0'})
	try:
		os.remove(shared.pidfile)
	except:
		pass
	try:
		jeedom_socket.close()
	except:
		pass
	try:
		jeedom_serial.close()
	except:
		pass
	logging.debug("Exit 0")
	sys.stdout.flush()
	os._exit(0)

# ----------------------------------------------------------------------------

parser = argparse.ArgumentParser(
    description='Desmond Daemon for Jeedom plugin')
parser.add_argument("--device", help="jeedomID", type=str)
parser.add_argument("--printer", help="IPprinter", type=str)
parser.add_argument("--token", help="Token", type=str)
parser.add_argument("--typemachine", help="Machine type (A200-300 or U1(clipper))", type=str)
parser.add_argument("--loglevel", help="Log Level for the daemon", type=str)
parser.add_argument("--callback", help="Callback", type=str)
parser.add_argument("--apikey", help="Apikey", type=str)
parser.add_argument("--cycle", help="Cycle to send event", type=str)
parser.add_argument("--pid", help="Pid file", type=str)
parser.add_argument("--socketport", help="Port for Zigbee server", type=str)
args = parser.parse_args()

if args.device:
	shared.device = args.device
if args.printer:
	shared.printer = args.printer
if args.token:
	shared.token = args.token
	if shared.token == "none":
		shared.token = ""
if args.typemachine:
	shared.typemachine = args.typemachine
if args.loglevel:
    shared.log_level = args.loglevel
if args.callback:
    shared.callback = args.callback
if args.apikey:
    shared.apikey = args.apikey
if args.pid:
    shared.pidfile = args.pid
if args.cycle:
    shared.cycle = float(args.cycle)
if args.socketport:
	shared.socket_port = args.socketport
		
shared.socket_port = int(shared.socket_port)

jeedom_utils.set_log_level(shared.log_level)

logging.info('Start demond')
logging.info('Log level : '+str(shared.log_level))
logging.info('Socket port : '+str(shared.socket_port))
logging.info('Socket host : '+str(shared.socket_host))
logging.info('PID file : '+str(shared.pidfile))
logging.info('Apikey : '+str(shared.apikey))
logging.info('Device : '+str(shared.device))
logging.info('Printer : '+str(shared.printer))
logging.info('Token : '+str(shared.token))
logging.info('Machine type : '+str(shared.typemachine))
logging.info('Callback : '+str(shared.callback))
logging.info('Cycle : '+str(shared.cycle))

signal.signal(signal.SIGINT, handler)
signal.signal(signal.SIGTERM, handler)	

try:
	jeedom_utils.write_pid(str(shared.pidfile))
	shared.JEEDOM_COM = jeedom_com(apikey = shared.apikey,url = shared.callback,cycle=shared.cycle)
	if not shared.JEEDOM_COM.test():
		logging.error('Network communication issues. Please fix your Jeedom network configuration.')
		shutdown()
	jeedom_socket = jeedom_socket(port=shared.socket_port,address=shared.socket_host)
	listen()
except Exception as e:
	logging.error('Fatal error : '+str(e))
	logging.info(traceback.format_exc())
	shutdown()
