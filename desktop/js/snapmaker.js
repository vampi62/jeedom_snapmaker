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

/* Anciennes valeurs de type (version beta) => identifiant actuel */
var SNAPMAKER_LEGACY_TYPES = {'A200-300': 'snapmaker2', 'U1(clipper)': 'u1'}

/* Création d'un équipement : le type de machine est choisi ici et ne pourra plus changer */
function snapmakerAddEqLogic(_machineType) {
  var machineType = snapmakerMachineTypes[_machineType] || {label: _machineType}
  jeeDialog.prompt("{{Nom de l'imprimante}} (" + machineType.label + ") ?", function(result) {
    if (result === null || result.trim() === '') {
      return
    }
    jeedom.eqLogic.save({
      type: eqType,
      eqLogics: [{name: result.trim(), configuration: {typemachine: _machineType}}],
      error: function(error) {
        jeedomUtils.showAlert({message: error.message, level: 'danger'})
      },
      success: function(_data) {
        jeedomUtils.loadPage('index.php?v=d&m=' + eqType + '&p=' + eqType + '&id=' + _data.id + '&saveSuccessFull=1')
      }
    })
  })
}

/* Appelée par le core à l'affichage d'un équipement */
function printEqLogic(_eqLogic) {
  var configuration = _eqLogic.configuration || {}
  var type = configuration.typemachine || 'snapmaker2'
  type = SNAPMAKER_LEGACY_TYPES[type] || type
  var select = document.querySelector('.eqLogicAttr[data-l1key="configuration"][data-l2key="typemachine"]')
  if (select) {
    select.value = type
  }
  var usesToken = snapmakerMachineTypes[type] ? snapmakerMachineTypes[type].usesToken : true
  document.querySelectorAll('.snapmakerToken').forEach(function(element) {
    element.style.display = usesToken ? '' : 'none'
  })
}

document.getElementById('div_pageContainer').addEventListener('click', function(event) {
  var target = event.target.closest('.snapmakerAdd')
  if (target) {
    snapmakerAddEqLogic(target.getAttribute('data-machine_type'))
    return
  }
  if (event.target.closest('#bt_snapmakerResetToken')) {
    document.querySelector('.eqLogicAttr[data-l1key="configuration"][data-l2key="tokenapihttp"]').value = ''
    jeedomUtils.showAlert({message: "{{Jeton effacé : sauvegardez puis reconnectez l'imprimante et validez la connexion sur son écran}}", level: 'warning'})
    return
  }
  target = event.target.closest('.listCmdInfo, .listCmdAction')
  if (target) {
    var input = target.closest('.form-group').querySelector('.eqLogicAttr')
    jeedom.cmd.getSelectModal({cmd: {type: target.classList.contains('listCmdInfo') ? 'info' : 'action'}}, function(result) {
      input.value = result.human
    })
  }
})

/* Fonction permettant l'affichage des commandes dans l'équipement */
function addCmdToTable(_cmd) {
  if (!isset(_cmd)) {
    var _cmd = {configuration: {}}
  }
  if (!isset(_cmd.configuration)) {
    _cmd.configuration = {}
  }
  var tr = '<tr class="cmd" data-cmd_id="' + init(_cmd.id) + '">'
  tr += '<td class="hidden-xs">'
  tr += '<span class="cmdAttr" data-l1key="id"></span>'
  tr += '</td>'
  tr += '<td>'
  tr += '<div class="input-group">'
  tr += '<input class="cmdAttr form-control input-sm roundedLeft" data-l1key="name" placeholder="{{Nom de la commande}}">'
  tr += '<span class="input-group-btn"><a class="cmdAction btn btn-sm btn-default" data-l1key="chooseIcon" title="{{Choisir une icône}}"><i class="fas fa-icons"></i></a></span>'
  tr += '<span class="cmdAttr input-group-addon roundedRight" data-l1key="display" data-l2key="icon" style="font-size:19px;padding:0 5px 0 0!important;"></span>'
  tr += '</div>'
  tr += '<select class="cmdAttr form-control input-sm" data-l1key="value" style="display:none;margin-top:5px;" title="{{Commande info liée}}">'
  tr += '<option value="">{{Aucune}}</option>'
  tr += '</select>'
  tr += '</td>'
  tr += '<td>'
  tr += '<span class="cmdAttr" data-l1key="logicalId" style="font-size:0.85em;opacity:0.7;"></span><br>'
  tr += '<span class="type" type="' + init(_cmd.type) + '">' + jeedom.cmd.availableType() + '</span>'
  tr += '<span class="subType" subType="' + init(_cmd.subType) + '"></span>'
  tr += '</td>'
  tr += '<td>'
  tr += '<label class="checkbox-inline"><input type="checkbox" class="cmdAttr" data-l1key="isVisible" checked/>{{Afficher}}</label> '
  tr += '<label class="checkbox-inline"><input type="checkbox" class="cmdAttr" data-l1key="isHistorized" checked/>{{Historiser}}</label> '
  tr += '<label class="checkbox-inline"><input type="checkbox" class="cmdAttr" data-l1key="display" data-l2key="invertBinary"/>{{Inverser}}</label> '
  tr += '<div style="margin-top:7px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="minValue" placeholder="{{Min}}" title="{{Min}}" style="width:30%;max-width:80px;display:inline-block;margin-right:2px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="maxValue" placeholder="{{Max}}" title="{{Max}}" style="width:30%;max-width:80px;display:inline-block;margin-right:2px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="unite" placeholder="{{Unité}}" title="{{Unité}}" style="width:30%;max-width:80px;display:inline-block;margin-right:2px;">'
  tr += '</div>'
  tr += '</td>'
  tr += '<td>'
  tr += '<span class="cmdAttr" data-l1key="htmlstate"></span>'
  tr += '</td>'
  tr += '<td>'
  if (is_numeric(_cmd.id)) {
    tr += '<a class="btn btn-default btn-xs cmdAction" data-action="configure"><i class="fas fa-cogs"></i></a> '
    tr += '<a class="btn btn-default btn-xs cmdAction" data-action="test"><i class="fas fa-rss"></i> {{Tester}}</a>'
  }
  tr += '<i class="fas fa-minus-circle pull-right cmdAction cursor" data-action="remove" title="{{Supprimer la commande}}"></i></td>'
  tr += '</tr>'
  document.getElementById('table_cmd').getElementsByTagName('tbody')[0].insertAdjacentHTML('beforeend', tr)
  tr = document.querySelectorAll('#table_cmd tbody tr').last()
  jeedom.eqLogic.buildSelectCmd({
    id: document.querySelector('.eqLogicAttr[data-l1key=id]').value,
    filter: {type: 'info'},
    error: function(error) {
      jeedomUtils.showAlert({message: error.message, level: 'danger'})
    },
    success: function(result) {
      tr.querySelector('.cmdAttr[data-l1key=value]').insertAdjacentHTML('beforeend', result)
      tr.setJeeValues(_cmd, '.cmdAttr')
      jeedom.cmd.changeType(tr, init(_cmd.subType))
    }
  })
}
