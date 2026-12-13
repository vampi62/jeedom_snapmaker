<?php
/* This file is part of Jeedom.
*
* Jeedom is free software: you can redistribute it and/or modify
* it under the terms of the GNU General Public License as published by
* the Free Software Foundation, either version 2 of the License, or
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

require_once dirname(__FILE__) . '/../../../core/php/core.inc.php';

// Fonction exécutée automatiquement après la mise à jour du plugin
function snapmaker_update() {
	$legacyPorts = array();
	foreach (eqLogic::byType('snapmaker') as $eqLogic) {
		// Passage à un démon unique : le port et le cycle ne sont plus par équipement.
		$port = intval($eqLogic->getConfiguration('socketport', 0));
		if ($port > 0) {
			$legacyPorts[] = $port;
		}
		$eqLogic->setConfiguration('socketport', null);
		$eqLogic->setConfiguration('cycle', null);
		// Identifiants de type : "A200-300" => "snapmaker2", "U1(clipper)" => "u1", vide => "snapmaker2"
		$eqLogic->setConfiguration('typemachine', snapmaker::normalizeMachineType($eqLogic->getConfiguration('typemachine', '')));
		if ($eqLogic->getConfiguration('tokenapihttp', '') == 'none') {
			$eqLogic->setConfiguration('tokenapihttp', '');
		}
		log::remove('snapmakerd_' . $eqLogic->getId());
		config::remove('lastDeamonLaunchTime_' . $eqLogic->getId(), 'snapmaker');
		// postSave : création des nouvelles commandes, sous-types numériques...
		$eqLogic->save();
	}
	// Le port du premier ancien démon est connu pour être libre : on le reprend.
	if (count($legacyPorts) > 0 && snapmaker::getSocketPort() == snapmaker::DEFAULT_SOCKET_PORT) {
		config::save('socketport', min($legacyPorts), 'snapmaker');
	}
	foreach (glob(jeedom::getTmpFolder('snapmaker') . '/deamon_*.pid') as $file) {
		@unlink($file);
	}
}

// Fonction exécutée automatiquement après la suppression du plugin
function snapmaker_remove() {
	foreach (eqLogic::byType('snapmaker') as $eqLogic) {
		$eqLogic->remove();
	}
}
