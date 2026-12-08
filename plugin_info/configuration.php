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

require_once dirname(__FILE__) . '/../../../core/php/core.inc.php';
include_file('core', 'authentification', 'php');
if (!isConnect()) {
  include_file('desktop', '404', 'php');
  die();
}
?>
<form class="form-horizontal">
  <fieldset>
    <legend><i class="fas fa-server"></i> {{Démon}}</legend>
    <div class="form-group">
      <label class="col-md-4 control-label">{{Port du démon}}
        <sup><i class="fas fa-question-circle tooltips" title="{{Port local (TCP) utilisé par Jeedom pour envoyer les commandes au démon. Un seul port pour toutes les imprimantes. Le démon redémarre automatiquement si la valeur change.}}"></i></sup>
      </label>
      <div class="col-md-4">
        <input class="configKey form-control" data-l1key="socketport" type="number" min="1024" max="65535" placeholder="12100">
      </div>
    </div>
    <div class="form-group">
      <label class="col-md-4 control-label">{{Cycle d'envoi vers Jeedom (s)}}
        <sup><i class="fas fa-question-circle tooltips" title="{{Le démon regroupe les valeurs de toutes les imprimantes et les transmet à Jeedom à ce rythme (0.3 à 2 secondes).}}"></i></sup>
      </label>
      <div class="col-md-4">
        <input class="configKey form-control" data-l1key="cycle" type="number" min="0.1" max="5" step="0.1" placeholder="0.5">
      </div>
    </div>
  </fieldset>
</form>
