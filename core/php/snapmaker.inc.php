<?php
/* This file is part of Jeedom.
*
* Jeedom is free software: you can redistribute it and/or modify
* it under the terms of the GNU General Public License as published by
* the Free Software Foundation, either version 3 of the License, or
* (at your option) any later version.
*
* Jeedom is distributed in the hope that it will be useful,
* but WITHOUT ANY WARRANTY; without even the implied warranty of
* MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
* GNU General Public License for more details.
*
* You should have received a copy of the GNU General Public License
* along with Jeedom. If not, see <http://www.gnu.org/licenses/>.
*/

/*
* Callback du démon snapmakerd.
*
* {"daemonStarted": "1"}                       : le démon vient de démarrer
* {"devices": {"<eqLogic id>": {"<logicalId>": valeur, ...}}} : valeurs des imprimantes
*/

require_once __DIR__  . '/../../../../core/php/core.inc.php';

if (!jeedom::apiAccess(init('apikey'), 'snapmaker')) {
	echo __('Vous n\'etes pas autorisé à effectuer cette action', __FILE__);
	die();
}
if (isset($_GET['test'])) {
	echo 'OK';
	die();
}
$result = json_decode(file_get_contents('php://input'), true);
if (!is_array($result)) {
	die();
}
log::add('snapmaker', 'debug', __('Démon :', __FILE__) . ' ' . json_encode($result, JSON_UNESCAPED_UNICODE));

if (isset($result['daemonStarted'])) {
	log::add('snapmaker', 'info', __('Démon démarré, envoi de la liste des imprimantes', __FILE__));
	snapmaker::syncAllPrinters();
}

if (isset($result['devices']) && is_array($result['devices'])) {
	foreach ($result['devices'] as $id => $data) {
		$eqLogic = snapmaker::byId($id);
		if (!is_object($eqLogic) || $eqLogic->getEqType_name() != 'snapmaker') {
			log::add('snapmaker', 'debug', __('Aucune imprimante avec l\'id', __FILE__) . ' ' . $id);
			continue;
		}
		if (is_array($data)) {
			$eqLogic->updateFromDaemon($data);
		}
	}
}
