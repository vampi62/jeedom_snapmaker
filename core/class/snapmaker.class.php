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

/* * ***************************Includes********************************* */
require_once __DIR__  . '/../../../../core/php/core.inc.php';

class snapmaker extends eqLogic {
  /*     * *************************Attributs****************************** */

  const DEFAULT_TYPE = 'snapmaker2';
  const DEFAULT_SOCKET_PORT = 12100;
  const DEFAULT_CYCLE = 0.5;
  /** Code de retour : commande refusée par Jeedom à cause de l'état de l'imprimante */
  const RC_REFUSED = 5;
  /** Anciennes valeurs de typemachine (version beta) => identifiant actuel */
  const LEGACY_TYPES = array('A200-300' => 'snapmaker2', 'U1(clipper)' => 'u1');

  /** @var array|null définitions des types de machine (cache) */
  private static $_machineTypes = null;
  /** @var array|null commandes communes à tous les types (cache) */
  private static $_commonCommands = null;

  /*     * ***********************Types de machine************************* */

  /**
   * Types de machine disponibles, lus dans core/config/machines/<type>.json.
   * Ajouter un type = ajouter ce fichier, un template de widget
   * (core/template/dashboard/<widget>.html, avec au besoin son initialisation dans
   * snapmaker.js) et une classe dans le démon
   * (resources/snapmakerd/machines/).
   *
   * Les textes des fichiers de définition (label, description, noms des commandes)
   * sont écrits {{ainsi}} : le workflow de traduction les extrait sous la clé du
   * fichier JSON, et ils sont traduits ici avec cette même clé.
   *
   * @return array identifiant => définition (textes traduits)
   */
  public static function getMachineTypes() {
    if (self::$_machineTypes === null) {
      self::$_machineTypes = array();
      foreach (glob(__DIR__ . '/../config/machines/*.json') as $file) {
        $type = basename($file, '.json');
        if ($type == 'common') {
          continue;
        }
        $definition = json_decode(file_get_contents($file), true);
        if (!is_array($definition)) {
          log::add(__CLASS__, 'error', __('Définition de type de machine invalide :', __FILE__) . ' ' . $file);
          continue;
        }
        $definition['id'] = $type;
        $i18n = self::getDefinitionI18nName($file);
        foreach (array('label', 'description') as $key) {
          if (isset($definition[$key])) {
            $definition[$key] = translate::exec($definition[$key], $i18n);
          }
        }
        $definition['commands'] = self::tagCommandsI18n(isset($definition['commands']) ? $definition['commands'] : array(), $i18n);
        self::$_machineTypes[$type] = $definition;
      }
    }
    return self::$_machineTypes;
  }

  /** Clé de traduction d'un fichier de définition (identique à celle du fichier i18n). */
  private static function getDefinitionI18nName($_file) {
    return 'plugins/' . __CLASS__ . '/core/config/machines/' . basename($_file);
  }

  /** Mémorise dans chaque commande la clé de traduction de son fichier de définition. */
  private static function tagCommandsI18n(array $_commands, $_i18n) {
    foreach ($_commands as &$command) {
      $command['i18n'] = $_i18n;
    }
    unset($command);
    return $_commands;
  }

  public static function getMachineType($_type) {
    $types = self::getMachineTypes();
    return isset($types[$_type]) ? $types[$_type] : null;
  }

  public static function normalizeMachineType($_type) {
    $_type = trim((string) $_type);
    if ($_type == '') {
      return self::DEFAULT_TYPE;
    }
    $legacy = self::LEGACY_TYPES;
    return array_key_exists($_type, $legacy) ? $legacy[$_type] : $_type;
  }

  private static function getCommonCommands() {
    if (self::$_commonCommands === null) {
      $file = __DIR__ . '/../config/machines/common.json';
      $common = json_decode(file_get_contents($file), true);
      $commands = (is_array($common) && isset($common['commands'])) ? $common['commands'] : array();
      self::$_commonCommands = self::tagCommandsI18n($commands, self::getDefinitionI18nName($file));
    }
    return self::$_commonCommands;
  }

  /** Identifiant du type de machine de l'équipement. */
  public function getMachineTypeId() {
    return self::normalizeMachineType($this->getConfiguration('typemachine', ''));
  }

  /** Définition du type de machine de l'équipement. */
  public function getMachineDefinition() {
    $definition = self::getMachineType($this->getMachineTypeId());
    return is_array($definition) ? $definition : array();
  }

  /**
   * Commandes de l'équipement (communes + spécifiques au type), indexées par logicalId.
   * @return array
   */
  public function getCommandDefinitions() {
    $definition = $this->getMachineDefinition();
    $commands = array();
    $specific = isset($definition['commands']) ? $definition['commands'] : array();
    foreach (array_merge(self::getCommonCommands(), $specific) as $command) {
      $commands[$command['logicalId']] = $command;
    }
    return $commands;
  }

  /*     * ***********************Methode static*************************** */

  /** Fonction exécutée automatiquement toutes les minutes par Jeedom */
  public static function cron() {
    if (self::deamon_info()['state'] != 'ok') {
      return;
    }
    foreach (self::byType(__CLASS__, true) as $eqLogic) {
      try {
        $eqLogic->checkAutoConnect();
        $eqLogic->checkAutoShutdown();
      } catch (Exception $e) {
        log::add(__CLASS__, 'error', $eqLogic->getHumanName() . ' : ' . $e->getMessage());
      }
    }
  }

  /** Relance une connexion si l'auto-reconnexion est active et l'imprimante déconnectée. */
  public function checkAutoConnect() {
    if ($this->getInfoValue('autoconnect') == '1' && $this->getInfoValue('statusconnect', '0') == '0') {
      $this->sendCommand('connect');
    }
  }

  /** Arrêt automatique : déconnexion puis coupure de l'alimentation une fois le travail terminé. */
  public function checkAutoShutdown() {
    if ($this->getInfoValue('autoshutdown') != '1' || $this->getInfoValue('statusconnect') != '1' || $this->getInfoValue('printStatus') != 'IDLE') {
      return;
    }
    log::add(__CLASS__, 'info', $this->getHumanName() . ' : ' . __('travail terminé, arrêt automatique', __FILE__));
    $this->sendCommand('disconnect');
    $this->checkAndUpdateCmd('autoshutdown', '0');
    $powerOff = self::getLinkedCmd($this->getConfiguration('offalim'));
    if (is_object($powerOff)) {
      sleep(5); // laisse le temps au démon de fermer la session avant la coupure
      $powerOff->execCmd();
    }
  }

  /** Commande Jeedom désignée par une configuration de la forme "#123#". */
  public static function getLinkedCmd($_value) {
    $id = str_replace('#', '', trim((string) $_value));
    return ($id == '' || !is_numeric($id)) ? null : cmd::byId($id);
  }

  /*     * *********************Méthodes d'instance************************* */

  public function preInsert() {
    $this->setConfiguration('typemachine', $this->getMachineTypeId());
    // le jeton d'une imprimante n'est jamais hérité (duplication d'équipement)
    $this->setConfiguration('tokenapihttp', '');
  }

  public function preSave() {
    $type = $this->getMachineTypeId();
    if (self::getMachineType($type) === null) {
      throw new Exception(__('Type de machine inconnu :', __FILE__) . ' ' . $type);
    }
    if ($this->getId() != '') {
      $stored = self::byId($this->getId());
      if (is_object($stored) && $stored->getConfiguration('typemachine', '') != '' && $stored->getMachineTypeId() != $type) {
        throw new Exception(__('Le type de machine ne peut pas être modifié après la création de l\'équipement. Créez un nouvel équipement pour un autre type de machine.', __FILE__));
      }
    }
    $this->setConfiguration('typemachine', $type);
    $this->setConfiguration('adresseip', trim((string) $this->getConfiguration('adresseip', '')));
    foreach (array('statusalim', 'onalim', 'offalim') as $key) {
      if ($this->getConfiguration($key, '') != '' && !is_object(self::getLinkedCmd($this->getConfiguration($key)))) {
        $this->setConfiguration($key, '');
      }
    }
  }

  public function postSave() {
    $this->createCommands();
    $path = $this->getDataPath();
    if (!file_exists($path)) {
      mkdir($path, 0775, true);
    }
    // les fichiers ne sont accessibles que via l'ajax du plugin (utilisateur connecté)
    $htaccess = dirname($path) . '/.htaccess';
    if (!file_exists($htaccess)) {
      file_put_contents($htaccess, "Order allow,deny\nDeny from all\n");
    }
    $this->syncDaemon();
  }

  public function preRemove() {
    self::sendToDaemon(array('cmd' => 'printer_remove', 'id' => $this->getId()));
    $path = $this->getDataPath();
    if (is_dir($path)) {
      foreach (array_diff(scandir($path), array('.', '..')) as $file) {
        @unlink($path . '/' . $file);
      }
      @rmdir($path);
    }
  }

  /** Crée les commandes manquantes et met à jour type / sous-type des existantes. */
  public function createCommands() {
    $order = count($this->getCmd());
    foreach ($this->getCommandDefinitions() as $logicalId => $definition) {
      $cmd = $this->getCmd(null, $logicalId);
      if (!is_object($cmd)) {
        $cmd = new snapmakerCmd();
        $cmd->setEqLogic_id($this->getId());
        $cmd->setLogicalId($logicalId);
        $name = translate::exec($definition['name'], isset($definition['i18n']) ? $definition['i18n'] : __FILE__);
        if (is_object(cmd::byEqLogicIdCmdName($this->getId(), $name))) {
          $name .= ' (' . $logicalId . ')';
        }
        $cmd->setName($name);
        $cmd->setOrder($order++);
        $cmd->setIsVisible((isset($definition['visible']) && !$definition['visible']) ? 0 : 1);
        if (isset($definition['unit'])) {
          $cmd->setUnite($definition['unit']);
        }
      }
      $cmd->setType($definition['type']);
      $cmd->setSubType($definition['subType']);
      $cmd->setGeneric_type($definition['type'] == 'info' ? 'GENERIC_INFO' : 'GENERIC_ACTION');
      if (!empty($definition['repeatEvent'])) {
        $cmd->setConfiguration('repeatEventManagement', 'always');
      }
      $cmd->save();
    }
  }

  /** Valeur courante d'une commande info (ou $_default si elle n'existe pas). */
  public function getInfoValue($_logicalId, $_default = '') {
    $cmd = $this->getCmd('info', $_logicalId);
    return is_object($cmd) ? $cmd->execCmd() : $_default;
  }

  public function getImage() {
    if (method_exists($this, 'getCustomImage') && $this->getCustomImage() !== null) {
      return $this->getCustomImage();
    }
    $definition = $this->getMachineDefinition();
    if (isset($definition['image']) && file_exists(__DIR__ . '/../../' . $definition['image'])) {
      return 'plugins/' . __CLASS__ . '/' . $definition['image'];
    }
    return parent::getImage();
  }

  /*     * ***********************Fichiers***************************** */

  /** Répertoire de stockage des fichiers de l'imprimante. */
  public function getDataPath() {
    return __DIR__ . '/../../data/' . $this->getId();
  }

  /** Extensions de fichier acceptées par ce type de machine. */
  public function getFileExtensions() {
    $definition = $this->getMachineDefinition();
    return isset($definition['fileExtensions']) ? $definition['fileExtensions'] : array('.gcode');
  }

  /**
   * Chemin complet d'un fichier de l'imprimante, ou null s'il n'existe pas.
   * Seul le nom du fichier est conservé (pas de remontée de répertoire possible).
   */
  public function resolveFile($_name) {
    $name = basename(str_replace('\\', '/', (string) $_name));
    if ($name == '' || $name == '.' || $name == '..') {
      return null;
    }
    $path = $this->getDataPath() . '/' . $name;
    return is_file($path) ? $path : null;
  }

  /** Met à jour la commande filelist (JSON) à partir des fichiers stockés. */
  public function refreshFileList() {
    $files = array();
    $path = $this->getDataPath();
    if (is_dir($path)) {
      foreach (array_diff(scandir($path), array('.', '..')) as $file) {
        if (!is_file($path . '/' . $file)) {
          continue;
        }
        $header = self::readGcodeHeader($path . '/' . $file);
        $files[] = array(
          'name' => $file,
          'size' => self::formatSize(filesize($path . '/' . $file)),
          'date' => date('Y-m-d H:i:s', filemtime($path . '/' . $file)),
          'type' => $header['header_type'],
          'lines' => $header['file_total_lines'],
          'time' => $header['estimated_time'],
          'tool' => $header['tool_head'],
          'rotate' => $header['is_rotate'],
        );
      }
    }
    $this->checkAndUpdateCmd('filelist', json_encode($files, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
  }

  /** Lit les métadonnées de l'en-tête d'un fichier G-code (Luban, Orca, Cura...). */
  public static function readGcodeHeader($_path) {
    $header = array('file_total_lines' => 'unknown', 'estimated_time' => 'unknown', 'header_type' => 'unknown', 'tool_head' => 'unknown', 'is_rotate' => 'unknown');
    $keys = array(
      ';file_total_lines:' => 'file_total_lines',
      ';estimated_time(s):' => 'estimated_time',
      ';TIME:' => 'estimated_time',
      ';header_type:' => 'header_type',
      ';tool_head:' => 'tool_head',
      ';is_rotate:' => 'is_rotate',
    );
    $handle = @fopen($_path, 'r');
    if ($handle === false) {
      return $header;
    }
    for ($i = 0; $i < 100 && ($line = fgets($handle)) !== false; $i++) {
      foreach ($keys as $prefix => $key) {
        $position = strpos($line, $prefix);
        if ($position !== false) {
          $header[$key] = trim(substr($line, $position + strlen($prefix)));
        }
      }
    }
    fclose($handle);
    return $header;
  }

  /**
   * Construit le contenu d'un fichier de reprise d'impression 3D.
   *
   * Le fichier reprend l'en-tête du fichier d'origine (compteurs ajustés),
   * rétablit les températures (en attendant la chauffe), l'extrusion et la hauteur Z, puis enchaîne sur les
   * lignes restant à imprimer.
   *
   * @param array  $_lines      lignes du fichier d'origine
   * @param int    $_lineNumber ligne en cours au moment de l'interruption
   * @param float  $_percent    avancement au moment de l'interruption (0 à 100)
   * @param string $_toolHead   tête d'impression (en-tête ;tool_head:)
   * @return string
   */
  public static function buildResumeFile(array $_lines, $_lineNumber, $_percent, $_toolHead) {
    $dual = ($_toolHead == 'dualExtruderToolheadForSM2');
    $total = count($_lines);
    $_lineNumber = max(1, min($_lineNumber, $total));

    // Recherche, en remontant depuis la ligne interrompue, de la hauteur Z, des
    // positions d'extrusion et (double extrusion) de l'outil actif.
    $z = null;
    $extrusion = array();
    $activeTool = null;
    $pendingE = null;
    for ($i = $_lineNumber - 1; $i >= 0; $i--) {
      $parts = explode(';', $_lines[$i], 2);
      $line = trim($parts[0]);
      if ($line == '') {
        continue;
      }
      if ($z === null && preg_match('/^G[01]\b.*\bZ(-?\d+(?:\.\d+)?)/i', $line, $matches)) {
        $z = $matches[1];
      }
      if ($pendingE === null && preg_match('/^G[01]\b.*\bE(-?\d+(?:\.\d+)?)/i', $line, $matches)) {
        $pendingE = $matches[1];
      }
      if ($dual && preg_match('/^T([01])\b/i', $line, $matches)) {
        $tool = intval($matches[1]);
        if ($activeTool === null) {
          $activeTool = $tool;
        }
        if (!isset($extrusion[$tool]) && $pendingE !== null) {
          $extrusion[$tool] = $pendingE;
        }
        $pendingE = null;
      }
      if (!$dual && $pendingE !== null) {
        $extrusion[0] = $pendingE;
      }
      if ($z !== null && isset($extrusion[0]) && (!$dual || (isset($extrusion[1]) && $activeTool !== null))) {
        break;
      }
    }
    if ($dual && $pendingE !== null && !isset($extrusion[0])) {
      $extrusion[0] = $pendingE; // aucun changement d'outil avant : outil par défaut T0
    }
    if ($dual && $activeTool === null) {
      $activeTool = 0;
    }
    if ($z === null) {
      throw new Exception(__('Impossible de trouver la hauteur Z de la ligne interrompue', __FILE__));
    }

    // En-tête : 40 premières lignes, compteurs ajustés et températures relevées.
    $header = array_slice($_lines, 0, 40);
    $remaining = 1 - ($_percent / 100);
    $temperatures = array('nozzle0' => null, 'nozzle1' => null, 'bed' => null);
    foreach ($header as $index => $line) {
      $value = (strpos($line, ':') !== false) ? trim(substr($line, strpos($line, ':') + 1)) : '';
      if (strpos($line, ';file_total_lines') === 0) {
        $header[$index] = ';file_total_lines: ' . max(0, intval($value) - $_lineNumber) . "\n";
      } else if (strpos($line, ';estimated_time') === 0) {
        $header[$index] = ';estimated_time(s): ' . round(floatval($value) * $remaining) . "\n";
      } else if (strpos($line, ';nozzle_temperature') === 0) {
        $temperatures['nozzle0'] = intval($value);
      } else if (strpos($line, ';nozzle_1_temperature') === 0) {
        $temperatures['nozzle1'] = intval($value);
      } else if (strpos($line, ';build_plate_temperature') === 0) {
        $temperatures['bed'] = intval($value);
      }
    }

    $resume = array();
    if ($temperatures['bed'] !== null) {
      $resume[] = 'M190 S' . $temperatures['bed']; // attend la température du plateau
    }
    if ($temperatures['nozzle0'] !== null) {
      $resume[] = 'T0';
      $resume[] = 'M109 S' . $temperatures['nozzle0']; // attend la température de la buse
      if (isset($extrusion[0])) {
        $resume[] = 'G92 E' . $extrusion[0];
      }
    }
    if ($dual && $temperatures['nozzle1'] !== null) {
      $resume[] = 'T1';
      $resume[] = 'M109 S' . $temperatures['nozzle1'];
      if (isset($extrusion[1])) {
        $resume[] = 'G92 E' . $extrusion[1];
      }
    }
    if ($dual) {
      $resume[] = 'T' . $activeTool;
    }
    $resume[] = 'G1 Z' . $z;

    $content = implode('', $header);
    if ($content != '' && substr($content, -1) != "\n") {
      $content .= "\n";
    }
    $content .= implode("\n", $resume) . "\n";
    return $content . implode('', array_slice($_lines, $_lineNumber - 1));
  }

  private static function formatSize($_size) {
    $units = array(__('o', __FILE__), __('Ko', __FILE__), __('Mo', __FILE__), __('Go', __FILE__), __('To', __FILE__));
    $i = 0;
    while ($_size >= 1024 && $i < count($units) - 1) {
      $_size /= 1024;
      $i++;
    }
    return round($_size, 2) . ' ' . $units[$i];
  }

  /*     * ***********************Démon***************************** */

  public static function getSocketPort() {
    return intval(config::byKey('socketport', __CLASS__, self::DEFAULT_SOCKET_PORT));
  }

  private static function getPidFile() {
    return jeedom::getTmpFolder(__CLASS__) . '/deamon.pid';
  }

  public static function deamon_info() {
    $return = array('log' => __CLASS__ . 'd', 'state' => 'nok', 'launchable' => 'ok');
    $pidFile = self::getPidFile();
    if (file_exists($pidFile)) {
      $pid = trim(file_get_contents($pidFile));
      if (is_numeric($pid) && posix_getsid((int) $pid)) {
        $return['state'] = 'ok';
      } else {
        shell_exec(system::getCmdSudo() . 'rm -f ' . escapeshellarg($pidFile) . ' 2>&1 > /dev/null');
      }
    }
    $port = self::getSocketPort();
    if ($port < 1 || $port > 65535) {
      $return['launchable'] = 'nok';
      $return['launchable_message'] = __('Le port du démon n\'est pas configuré', __FILE__);
    }
    return $return;
  }

  public static function deamon_start() {
    self::deamon_stop();
    $info = self::deamon_info();
    if ($info['launchable'] != 'ok') {
      throw new Exception(__('Veuillez vérifier la configuration du plugin', __FILE__));
    }
    $cycle = floatval(config::byKey('cycle', __CLASS__, self::DEFAULT_CYCLE));
    $path = realpath(__DIR__ . '/../../resources/snapmakerd');
    $cmd = '/usr/bin/python3 ' . escapeshellarg($path . '/snapmakerd.py');
    $cmd .= ' --loglevel ' . escapeshellarg(log::convertLogLevel(log::getLogLevel(__CLASS__)));
    $cmd .= ' --socketport ' . self::getSocketPort();
    $cmd .= ' --callback ' . escapeshellarg(network::getNetworkAccess('internal', 'proto:127.0.0.1:port:comp') . '/plugins/' . __CLASS__ . '/core/php/snapmaker.inc.php');
    $cmd .= ' --apikey ' . escapeshellarg(jeedom::getApiKey(__CLASS__));
    $cmd .= ' --cycle ' . escapeshellarg((string) ($cycle > 0 ? $cycle : self::DEFAULT_CYCLE));
    $cmd .= ' --pid ' . escapeshellarg(self::getPidFile());
    log::add(__CLASS__, 'info', __('Lancement du démon snapmakerd', __FILE__));
    exec($cmd . ' >> ' . log::getPathToLog(__CLASS__ . 'd') . ' 2>&1 &');
    config::save('daemonRunningConfig', array('socketport' => self::getSocketPort(), 'cycle' => $cycle), __CLASS__);
    for ($i = 0; $i < 20; $i++) {
      if (self::deamon_info()['state'] == 'ok') {
        log::add(__CLASS__, 'info', __('Démon snapmakerd démarré', __FILE__));
        return true;
      }
      sleep(1);
    }
    log::add(__CLASS__, 'error', __('Impossible de lancer le démon, vérifiez le log', __FILE__) . ' ' . __CLASS__ . 'd', 'unableStartDeamon');
    return false;
  }

  public static function deamon_stop() {
    $pidFile = self::getPidFile();
    if (file_exists($pidFile)) {
      system::kill(intval(trim(file_get_contents($pidFile))));
    }
    system::kill('snapmakerd.py'); // y compris les anciens démons (un par imprimante)
    system::fuserk((string) self::getSocketPort());
    sleep(1);
    foreach (self::byType(__CLASS__) as $eqLogic) {
      $eqLogic->checkAndUpdateCmd('statusconnect', '0');
    }
  }

  /** Redémarre le démon si le port ou le cycle a changé (enregistrement de la configuration). */
  private static function restartDaemonIfConfigChanged() {
    if (self::deamon_info()['state'] != 'ok') {
      return;
    }
    $running = config::byKey('daemonRunningConfig', __CLASS__, array());
    if (!is_array($running)) {
      $running = json_decode((string) $running, true);
    }
    $current = array('socketport' => self::getSocketPort(), 'cycle' => floatval(config::byKey('cycle', __CLASS__, self::DEFAULT_CYCLE)));
    if (is_array($running) && isset($running['socketport'], $running['cycle']) && intval($running['socketport']) == $current['socketport'] && floatval($running['cycle']) == $current['cycle']) {
      return;
    }
    log::add(__CLASS__, 'info', __('Configuration du démon modifiée : redémarrage', __FILE__));
    self::deamon_start();
  }

  public static function postConfig_socketport($_value) {
    self::restartDaemonIfConfigChanged();
  }

  public static function postConfig_cycle($_value) {
    self::restartDaemonIfConfigChanged();
  }

  /**
   * Envoie un message au démon (une ligne JSON sur le socket local).
   * @return bool true si le message a été transmis
   */
  public static function sendToDaemon(array $_params) {
    if (self::deamon_info()['state'] != 'ok') {
      log::add(__CLASS__, 'debug', __('Démon arrêté, message non envoyé :', __FILE__) . ' ' . (isset($_params['cmd']) ? $_params['cmd'] : ''));
      return false;
    }
    $_params['apikey'] = jeedom::getApiKey(__CLASS__);
    $payload = json_encode($_params, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    // quelques essais : le démon peut être en train d'ouvrir son socket (démarrage)
    for ($attempt = 0; $attempt < 5; $attempt++) {
      $socket = @socket_create(AF_INET, SOCK_STREAM, 0);
      if ($socket !== false && @socket_connect($socket, '127.0.0.1', self::getSocketPort())) {
        socket_write($socket, $payload, strlen($payload));
        socket_close($socket);
        return true;
      }
      if ($socket !== false) {
        socket_close($socket);
      }
      usleep(200000);
    }
    log::add(__CLASS__, 'error', __('Impossible de joindre le démon sur le port', __FILE__) . ' ' . self::getSocketPort());
    return false;
  }

  /** Configuration de l'imprimante transmise au démon. */
  public function getDaemonConfig() {
    return array(
      'type' => $this->getMachineTypeId(),
      'name' => $this->getName(),
      'host' => $this->getConfiguration('adresseip', ''),
      'token' => $this->getConfiguration('tokenapihttp', ''),
      'autoconnect' => $this->getInfoValue('autoconnect') == '1',
    );
  }

  /** Envoie une commande à cette imprimante via le démon. */
  public function sendCommand($_cmd, $_value = null, array $_params = array()) {
    log::add(__CLASS__, 'debug', $this->getHumanName() . ' : ' . $_cmd . ' ' . json_encode($_value));
    return self::sendToDaemon(array(
      'cmd' => $_cmd,
      'id' => $this->getId(),
      'value' => $_value,
      'params' => (object) $_params,
      // permet au démon de recréer l'imprimante s'il ne la connaît pas
      'config' => $this->getDaemonConfig(),
    ));
  }

  /** Déclare (ou retire) l'imprimante auprès du démon selon son état d'activation. */
  public function syncDaemon() {
    if ($this->getIsEnable()) {
      return self::sendToDaemon(array('cmd' => 'printer_add', 'id' => $this->getId(), 'config' => $this->getDaemonConfig()));
    }
    return self::sendToDaemon(array('cmd' => 'printer_remove', 'id' => $this->getId()));
  }

  /** Appelé au démarrage du démon : envoie la liste des imprimantes actives. */
  public static function syncAllPrinters() {
    foreach (self::byType(__CLASS__, true) as $eqLogic) {
      $eqLogic->syncDaemon();
    }
  }

  /**
   * Traite les valeurs remontées par le démon pour cette imprimante.
   * Les clés correspondent aux logicalId des commandes info.
   */
  public function updateFromDaemon(array $_data) {
    if (isset($_data['token'])) {
      if ((string) $_data['token'] != $this->getConfiguration('tokenapihttp', '')) {
        log::add(__CLASS__, 'info', $this->getHumanName() . ' : ' . __('nouveau jeton enregistré', __FILE__));
        $this->setConfiguration('tokenapihttp', (string) $_data['token']);
        $this->save(true);
      }
      unset($_data['token']);
    }
    if (isset($_data['printStatus']) && $_data['printStatus'] == 'IDLE' && $this->getInfoValue('printStatus') != 'IDLE') {
      $this->resetWorkSpeed();
    }
    if (isset($_data['fileName']) && $_data['fileName'] != $this->getInfoValue('fileName')) {
      $this->resetWorkSpeed();
    }
    foreach ($_data as $logicalId => $value) {
      if (is_array($value)) {
        continue;
      }
      $cmd = $this->getCmd('info', $logicalId);
      if (!is_object($cmd)) {
        log::add(__CLASS__, 'debug', $this->getHumanName() . ' : ' . $logicalId . ' ' . __('ignoré (pas de commande)', __FILE__));
        continue;
      }
      $this->checkAndUpdateCmd($cmd, is_bool($value) ? ($value ? 'true' : 'false') : $value);
    }
  }

  /** La consigne de vitesse (Snapmaker 2.0) n'est pas renvoyée par l'imprimante : retour à 100 %. */
  private function resetWorkSpeed() {
    if (is_object($this->getCmd('info', 'saveworkSpeed'))) {
      $this->checkAndUpdateCmd('saveworkSpeed', '100');
    }
  }

  /*     * **********************Widget*************************** */

  /**
   * Charge le template de widget d'un type et y insère les fragments communs
   * (#part:nom# => core/template/<version>/parts/nom.html), chacun traduit
   * avec son propre chemin.
   */
  private static function loadWidgetTemplate($_version, $_name) {
    if ($_name == '') {
      return '';
    }
    $html = getTemplate('core', $_version, $_name, __CLASS__);
    if ($html == '') {
      return '';
    }
    $html = translate::exec($html, 'plugins/' . __CLASS__ . '/core/template/' . $_version . '/' . $_name . '.html');
    return preg_replace_callback('/#part:([a-z0-9_]+)#/', function ($_matches) use ($_version) {
      $file = __DIR__ . '/../template/' . $_version . '/parts/' . $_matches[1] . '.html';
      if (!file_exists($file)) {
        return '';
      }
      return translate::exec(file_get_contents($file), 'plugins/' . __CLASS__ . '/core/template/' . $_version . '/parts/' . $_matches[1] . '.html');
    }, $html);
  }

  /** Données injectées dans le widget (commandes, valeurs, alimentation externe...). */
  public function getWidgetData() {
    $definition = $this->getMachineDefinition();
    $cmds = array();
    foreach ($this->getCmd() as $cmd) {
      if ($cmd->getLogicalId() == '') {
        continue;
      }
      $entry = array('id' => $cmd->getId(), 'type' => $cmd->getType());
      if ($cmd->getType() == 'info') {
        $entry['value'] = $cmd->execCmd();
        $entry['collectDate'] = $cmd->getCollectDate();
      }
      $cmds[$cmd->getLogicalId()] = $entry;
    }
    $power = array();
    foreach (array('status' => 'statusalim', 'on' => 'onalim', 'off' => 'offalim') as $key => $configuration) {
      $cmd = self::getLinkedCmd($this->getConfiguration($configuration));
      if (is_object($cmd)) {
        $power[$key] = array('id' => $cmd->getId());
        if ($cmd->getType() == 'info') {
          $power[$key]['value'] = $cmd->execCmd();
        }
      }
    }
    return array(
      'eqId' => $this->getId(),
      'type' => $this->getMachineTypeId(),
      'cmds' => $cmds,
      'power' => (object) $power,
      'extensions' => $this->getFileExtensions(),
    );
  }

  /**
   * Adresse du contrôleur JS du widget, servi par le core comme les autres JS de plugin.
   * L'empreinte du fichier dans l'adresse renouvelle le cache du navigateur après une mise à jour.
   */
  private static function getWidgetScriptUrl($_version) {
    $file = 'plugins/' . __CLASS__ . '/core/template/' . $_version . '/' . __CLASS__ . '.js';
    $path = __DIR__ . '/../template/' . $_version . '/' . __CLASS__ . '.js';
    if (!file_exists($path)) {
      return '';
    }
    return 'core/php/getResource.php?file=' . $file . '&md5=' . md5_file($path) . '&lang=' . translate::getLanguage();
  }

  public function toHtml($_version = 'dashboard') {
    $replace = $this->preToHtml($_version);
    if (!is_array($replace)) {
      return $replace;
    }
    $version = jeedom::versionAlias($_version);
    $definition = $this->getMachineDefinition();
    // template vide (version mobile...) : template_replace bascule sur le rendu standard du core
    $template = self::loadWidgetTemplate($version, isset($definition['widget']) ? $definition['widget'] : '');
    $replace['#eqLogic_class#'] = 'eqLogic_layout_default';
    $replace['#sm_js#'] = self::getWidgetScriptUrl($version);
    $replace['#machine_label#'] = htmlspecialchars(isset($definition['label']) ? $definition['label'] : $this->getMachineTypeId(), ENT_QUOTES, 'UTF-8');
    $replace['#file_accept#'] = implode(',', $this->getFileExtensions());
    // en dernier : le contenu des données n'est plus modifié par les autres remplacements
    $replace['#sm_data#'] = htmlspecialchars(json_encode($this->getWidgetData(), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), ENT_QUOTES, 'UTF-8');
    return $this->postToHtml($_version, template_replace($replace, $template));
  }
}

class snapmakerCmd extends cmd {
  /*     * *********************Methode d'instance************************* */

  /** Définition de la commande (core/config/machines/*.json). */
  public function getDefinition() {
    $definitions = $this->getEqLogic()->getCommandDefinitions();
    return isset($definitions[$this->getLogicalId()]) ? $definitions[$this->getLogicalId()] : null;
  }

  /** Signale au widget qu'une commande a été refusée à cause de l'état de l'imprimante. */
  private function refuse($_eqLogic, $_status) {
    log::add('snapmaker', 'info', $this->getHumanName() . ' : ' . __('commande refusée, état de l\'imprimante :', __FILE__) . ' ' . $_status);
    $_eqLogic->checkAndUpdateCmd('returnstatus', $this->getLogicalId() . ' : ' . snapmaker::RC_REFUSED);
  }

  public function execute($_options = array()) {
    /** @var snapmaker $eqLogic */
    $eqLogic = $this->getEqLogic();
    $definition = $this->getDefinition();
    if ($definition === null || $this->getType() != 'action') {
      return;
    }
    $status = $eqLogic->getInfoValue('printStatus');
    if (isset($definition['requireStatus']) && !in_array($status, $definition['requireStatus'])) {
      return $this->refuse($eqLogic, $status);
    }
    if (isset($definition['forbidStatus']) && in_array($status, $definition['forbidStatus'])) {
      return $this->refuse($eqLogic, $status);
    }

    if (isset($definition['local'])) {
      switch ($definition['local']) {
        case 'refreshFiles':
          $eqLogic->refreshFileList();
          break;
        case 'setInfo':
          $eqLogic->checkAndUpdateCmd($definition['info'], $definition['value']);
          break;
      }
      return;
    }
    if (!isset($definition['daemon'])) {
      return;
    }

    // valeur : fixe (définition) ou saisie (message / slider / select)
    $value = null;
    if (array_key_exists('value', $definition)) {
      $value = $definition['value'];
    } else if ($this->getSubType() == 'message') {
      $value = isset($_options['message']) ? trim((string) $_options['message']) : '';
    } else if ($this->getSubType() == 'slider') {
      $value = isset($_options['slider']) ? $_options['slider'] : null;
    } else if ($this->getSubType() == 'select') {
      $value = isset($_options['select']) ? $_options['select'] : null;
    }
    if ($this->getSubType() == 'message' && $value === '') {
      return;
    }
    if (!empty($definition['file'])) {
      $value = $eqLogic->resolveFile($value);
      if ($value === null) {
        $eqLogic->checkAndUpdateCmd('returnstatus', $definition['daemon'] . ' : 1');
        return;
      }
    }
    $params = isset($definition['params']) ? $definition['params'] : array();
    $eqLogic->sendCommand($definition['daemon'], $value, $params);
    if (isset($definition['storeInfo'])) {
      $eqLogic->checkAndUpdateCmd($definition['storeInfo'], $value);
    }
  }
}
