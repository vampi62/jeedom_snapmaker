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

try {
	require_once dirname(__FILE__) . '/../../../../core/php/core.inc.php';
	include_file('core', 'authentification', 'php');

	ajax::init(array('upload', 'download'));

	if (!isConnect()) {
		throw new Exception(__('401 - Accès non autorisé', __FILE__));
	}

	/** @var snapmaker $eqLogic */
	$eqLogic = snapmaker::byId(init('id'));
	if (!is_object($eqLogic) || $eqLogic->getEqType_name() != 'snapmaker') {
		throw new Exception(__('Imprimante introuvable :', __FILE__) . ' ' . init('id'));
	}

	if (init('action') == 'upload') {
		if (!isset($_FILES['file'])) {
			throw new Exception(__('Aucun fichier trouvé. Vérifiez le paramètre PHP (post size limit)', __FILE__));
		}
		if ($_FILES['file']['error'] != UPLOAD_ERR_OK) {
			throw new Exception(__('Impossible de téléverser le fichier (limite du serveur web ?)', __FILE__) . ' (' . $_FILES['file']['error'] . ')');
		}
		$name = basename(str_replace('\\', '/', $_FILES['file']['name']));
		$extension = strtolower((string) strrchr($name, '.'));
		if (!in_array($extension, $eqLogic->getFileExtensions())) {
			throw new Exception(__('Extension du fichier non valide (autorisé :', __FILE__) . ' ' . implode(', ', $eqLogic->getFileExtensions()) . ') : ' . $extension);
		}
		if (filesize($_FILES['file']['tmp_name']) > 500000000) {
			throw new Exception(__('Le fichier est trop gros (maximum 500Mo)', __FILE__));
		}
		$directory = $eqLogic->getDataPath();
		if (!file_exists($directory)) {
			mkdir($directory, 0775, true);
		}
		if (!move_uploaded_file($_FILES['file']['tmp_name'], $directory . '/' . $name)) {
			throw new Exception(__('Impossible de déplacer le fichier temporaire', __FILE__));
		}
		$eqLogic->refreshFileList();
		ajax::success();
	}

	if (init('action') == 'delete') {
		$file = $eqLogic->resolveFile(init('file'));
		if ($file === null) {
			throw new Exception(__('Impossible de trouver le fichier', __FILE__) . ' ' . init('file'));
		}
		if (!unlink($file)) {
			throw new Exception(__('Impossible de supprimer le fichier', __FILE__) . ' ' . init('file'));
		}
		$eqLogic->refreshFileList();
		ajax::success();
	}

	if (init('action') == 'download') {
		$file = $eqLogic->resolveFile(init('file'));
		if ($file === null) {
			throw new Exception(__('Impossible de trouver le fichier', __FILE__) . ' ' . init('file'));
		}
		$name = basename($file);
		header('Content-Type: application/octet-stream');
		header('Content-Disposition: attachment; filename="' . str_replace(array('"', "\r", "\n"), '', $name) . '"; filename*=UTF-8\'\'' . rawurlencode($name));
		header('Content-Length: ' . filesize($file));
		readfile($file);
		die();
	}

	if (init('action') == 'reprise') {
		$file = $eqLogic->resolveFile(init('file'));
		if ($file === null) {
			throw new Exception(__('Impossible de trouver le fichier', __FILE__) . ' ' . init('file'));
		}
		if (strtolower((string) strrchr($file, '.')) != '.gcode') {
			throw new Exception(__('Le fichier n\'est pas un .gcode', __FILE__));
		}
		$header = snapmaker::readGcodeHeader($file);
		if (!in_array($header['tool_head'], array('singleExtruderToolheadForSM2', 'dualExtruderToolheadForSM2'))) {
			throw new Exception(__('La reprise est disponible uniquement pour les impressions 3D Snapmaker', __FILE__));
		}
		$lineNumber = intval(init('line'));
		if ($lineNumber < 1) {
			throw new Exception(__('Ligne d\'interruption inconnue', __FILE__));
		}
		$content = snapmaker::buildResumeFile(file($file), $lineNumber, floatval(init('percent')), $header['tool_head']);
		file_put_contents($eqLogic->getDataPath() . '/reprise_' . basename($file), $content);
		$eqLogic->refreshFileList();
		ajax::success();
	}

	throw new Exception(__('Aucune méthode correspondante à', __FILE__) . ' : ' . init('action'));
	/*     * *********Catch exeption*************** */
} catch (Exception $e) {
	ajax::error(displayException($e), $e->getCode());
}
