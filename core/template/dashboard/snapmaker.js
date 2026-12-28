/* Contrôleur des widgets Snapmaker (Snapmaker 2.0 et U1).
 *
 * Fichier statique : chargé une seule fois par page (voir parts/footer.html) et mis en
 * cache par le navigateur. Il initialise chaque widget présent dans la page qui ne l'est pas
 * encore. Le balisage et les styles sont dans les templates de type et dans parts/.
 *
 * JavaScript natif uniquement : doit fonctionner sans jQuery ni Bootstrap.
 */
(function () {
	'use strict';

	if (window.snapmakerWidget) {
		window.snapmakerWidget.init();
		return;
	}

	/* Widgets affichés, indexés par data-eqLogic_uid */
	var widgets = {};
	var TRUE_VALUES = ['1', 'true', 'on', 'yes'];
	var AJAX_URL = 'plugins/snapmaker/core/ajax/snapmaker.ajax.php';

	function find(uid) {
		return document.querySelector('.snapmaker-widget[data-eqLogic_uid="' + uid + '"]');
	}

	/* Une seule fonction pour toutes les commandes et tous les affichages : le core ne l'abonne
	   qu'une fois par commande, même après de nombreux ré-affichages */
	function dispatch(_options) {
		Object.keys(widgets).forEach(function (uid) {
			var sm = widgets[uid];
			var key = sm.keys[_options.cmd_id];
			if (key && sm.root()) {
				sm.set(key, _options.display_value, _options);
			}
		});
	}

	/* Valeur affichée dans le champ d'une consigne numérique */
	function setpointShow(element, value) {
		var input = element.querySelector('.sm-input');
		if (!input) {
			return;
		}
		var number = parseFloat(value);
		var decimals = parseInt(element.getAttribute('data-decimals') || '0', 10);
		input.value = isNaN(number) ? '' : number.toFixed(decimals);
	}

	/* ====================================================================== Socle */
	function createWidget(element) {
		var uid = element.getAttribute('data-eqLogic_uid');
		var data = {};
		try {
			data = JSON.parse(element.querySelector('.sm-data').getAttribute('data-json'));
		} catch (error) {
			console.error('snapmaker : données du widget invalides', error);
		}
		data.cmds = data.cmds || {};
		var handlers = {};

		var sm = {
			uid: uid,
			data: data,
			state: {},
			/* Commandes info affichées : clé du widget => {id, value, collectDate}, et id => clé */
			infos: {},
			keys: {},
			// La racine est recherchée à chaque fois : le core peut la remplacer lors d'un rafraîchissement.
			root: function () {
				return find(uid);
			},
			q: function (selector) {
				var root = sm.root();
				return root ? root.querySelector(selector) : null;
			},
			qa: function (selector) {
				var root = sm.root();
				return root ? Array.prototype.slice.call(root.querySelectorAll(selector)) : [];
			},
			text: function (key) {
				var node = sm.q('.sm-i18n [data-sm-text="' + key + '"]');
				return node ? node.textContent.trim() : key;
			},
			/* Déclare une commande info à suivre sous la clé donnée */
			watch: function (key, cmd) {
				if (cmd && cmd.id) {
					sm.infos[key] = cmd;
					sm.keys[cmd.id] = key;
				}
			},
			/* Exécute une commande action de l'équipement (message optionnel) */
			exec: function (logicalId, message) {
				var cmd = data.cmds[logicalId];
				if (!cmd) {
					console.warn('snapmaker : commande inconnue ' + logicalId);
					return false;
				}
				var options = {id: cmd.id};
				if (message !== undefined && message !== null) {
					options.value = {message: String(message)};
				}
				jeedom.cmd.execute(options);
				return true;
			},
			/* Envoie une ou plusieurs lignes de G-code (commande execcomande) */
			gcode: function (lines) {
				(Array.isArray(lines) ? lines : [lines]).forEach(function (line) {
					sm.exec('execcomande', line);
				});
			},
			/* Abonnement à la valeur d'une commande info ('*' : toute modification) */
			on: function (logicalId, callback) {
				(handlers[logicalId] = handlers[logicalId] || []).push(callback);
			},
			set: function (logicalId, value, options) {
				options = options || {};
				sm.state[logicalId] = value;
				(handlers[logicalId] || []).concat(handlers['*'] || []).forEach(function (callback) {
					try {
						callback(value, options, logicalId);
					} catch (error) {
						console.error('snapmaker : ' + logicalId, error);
					}
				});
				sm.qa('[data-sm-value="' + logicalId + '"]').forEach(function (node) {
					node.textContent = sm.format(value, node.getAttribute('data-sm-format'));
					if (options.collectDate) {
						node.setAttribute('title', sm.text('valueOf') + ' ' + options.collectDate);
					}
				});
				sm.qa('[data-sm-toggle="' + logicalId + '"]').forEach(function (node) {
					node.classList.toggle('sm-active', sm.truthy(value));
				});
				sm.qa('[data-sm-setpoint="' + logicalId + '"]').forEach(function (node) {
					if (!node.smDirty) {
						setpointShow(node, value);
					}
				});
			},
			/* Attribut d'état posé sur la racine (data-sm-<nom>), utilisé par le CSS */
			flag: function (name, value) {
				var root = sm.root();
				if (root) {
					root.setAttribute('data-sm-' + name, value === undefined || value === null ? '' : String(value));
				}
			},
			truthy: function (value) {
				if (value === true) {
					return true;
				}
				var text = String(value === undefined || value === null ? '' : value).trim().toLowerCase();
				if (TRUE_VALUES.indexOf(text) !== -1) {
					return true;
				}
				var number = parseFloat(text);
				return !isNaN(number) && number > 0;
			},
			format: function (value, format) {
				var number = parseFloat(value);
				switch (format) {
					case 'temp': return isNaN(number) ? '-' : number.toFixed(1);
					case 'fraction': return isNaN(number) ? '-' : (number * 100).toFixed(1);
					case 'duration': return sm.formatDuration(value);
					case 'bool': return sm.truthy(value) ? sm.text('yes') : sm.text('no');
					default: return (value === undefined || value === null || value === '') ? '-' : String(value);
				}
			},
			formatDuration: function (value) {
				var seconds = parseInt(value, 10);
				if (isNaN(seconds) || seconds < 0) {
					return '-';
				}
				var hours = Math.floor(seconds / 3600);
				var minutes = Math.floor((seconds % 3600) / 60);
				return (hours > 0 ? hours + 'h ' : '') + (hours > 0 || minutes > 0 ? minutes + 'm ' : '') + (seconds % 60) + 's';
			},
			notify: function (message, level) {
				jeedomUtils.showAlert({message: message, level: level || 'info'});
			},
			confirm: function (message, callback) {
				if (typeof jeeDialog !== 'undefined' && typeof jeeDialog.confirm === 'function') {
					jeeDialog.confirm(message, function (result) {
						if (result) {
							callback();
						}
					});
				} else if (window.confirm(message)) {
					callback();
				}
			},
			/* Points d'extension du panneau des fichiers, redéfinis par le type de machine */
			isFileCompatible: function () {
				return true;
			},
			canResume: function () {
				return false;
			}
		};

		Object.keys(data.cmds).forEach(function (logicalId) {
			if (data.cmds[logicalId].type === 'info') {
				sm.watch(logicalId, data.cmds[logicalId]);
			}
		});

		/* ---- États communs ---- */
		sm.on('statusconnect', function (value) {
			sm.flag('connected', String(value) === '1' ? '1' : '0');
			sm.flag('auth', String(value) === '2' ? '1' : '0');
		});
		sm.on('printStatus', function (value) {
			sm.flag('status', String(value || '').toUpperCase());
		});

		/* ---- Retours de commande : notification ---- */
		sm.on('returnstatus', function (value, options) {
			if (options.initial) {
				return;
			}
			var parts = String(value).split(' : ');
			var command = parts[0];
			var code = parseInt(parts[parts.length - 1], 10);
			var transfer = (command === 'sendfile' || command === 'startprintfile' || command === 'start');
			if (transfer) {
				sm.qa('.sm-transfer-msg').forEach(function (node) { node.textContent = ''; });
			}
			if (code >= 200 && code < 300) {
				if (transfer) {
					sm.notify(sm.text('fileSent'), 'success');
				} else if (command !== 'execcomande') {
					sm.notify(sm.text('cmdOk') + ' ' + command, 'success');
				}
				return;
			}
			var message = (code >= 1 && code <= 6) ? sm.text('rc' + code) : sm.text('rcUnknown');
			sm.notify(message + ' (' + command + ' : ' + (isNaN(code) ? value : code) + ')', code === 5 ? 'warning' : 'danger');
		});
		return sm;
	}

	/* ====================================================================== Consignes, boutons, sections, panneaux */
	function setupControls(sm) {
		/* Repères des commandes action : le core anime l'icône "rafraîchir" du widget qui contient .cmd[data-cmd_id] */
		var markers = sm.q('.sm-data');
		Object.keys(sm.data.cmds).forEach(function (logicalId) {
			if (sm.data.cmds[logicalId].type === 'action' && logicalId !== 'refresh') {
				var marker = document.createElement('span');
				marker.className = 'cmd';
				marker.setAttribute('data-cmd_id', sm.data.cmds[logicalId].id);
				markers.appendChild(marker);
			}
		});

		/* Commande "rafraîchir" absente ou masquée : pas d'icône, comme sur les widgets standard */
		var refreshIcon = sm.q('.widget-name .cmd.refresh');
		if (refreshIcon && refreshIcon.getAttribute('data-cmd_id') === '') {
			refreshIcon.remove();
		}

		/* Consignes numériques : boutons -/+ et validation */
		sm.qa('[data-sm-setpoint]').forEach(function (element) {
			if (!element.querySelector('.sm-input')) {
				element.insertAdjacentHTML('beforeend', '<div class="input-group input-group-sm">' +
					'<span class="input-group-btn"><a class="btn btn-default sm-minus"><i class="fas fa-minus"></i></a></span>' +
					'<input type="text" class="form-control sm-input">' +
					'<span class="input-group-btn"><a class="btn btn-default sm-plus"><i class="fas fa-plus"></i></a>' +
					'<a class="btn btn-success sm-apply" title="' + sm.text('apply') + '"><i class="fas fa-check"></i></a></span></div>');
			}
			var input = element.querySelector('.sm-input');
			var min = parseFloat(element.getAttribute('data-min'));
			var max = parseFloat(element.getAttribute('data-max'));
			var step = parseFloat(element.getAttribute('data-step') || '1');
			function current() {
				var number = parseFloat(input.value);
				return isNaN(number) ? (isNaN(min) ? 0 : min) : number;
			}
			function change(delta) {
				var number = current() + delta;
				if (!isNaN(min)) {
					number = Math.max(min, number);
				}
				if (!isNaN(max)) {
					number = Math.min(max, number);
				}
				element.smDirty = true;
				setpointShow(element, number);
			}
			element.querySelector('.sm-minus').addEventListener('click', function () { change(-step); });
			element.querySelector('.sm-plus').addEventListener('click', function () { change(step); });
			input.addEventListener('input', function () { element.smDirty = true; });
			element.querySelector('.sm-apply').addEventListener('click', function () {
				change(0);
				element.smDirty = false;
				sm.exec(element.getAttribute('data-sm-action'), input.value);
			});
		});

		/* Boutons d'action : data-sm-exec (logicalId), data-sm-message, data-sm-confirm (clé du texte de confirmation) */
		sm.qa('[data-sm-exec]').forEach(function (element) {
			element.addEventListener('click', function () {
				var logicalId = element.getAttribute('data-sm-exec');
				var message = element.getAttribute('data-sm-message');
				var run = function () { sm.exec(logicalId, message === null ? undefined : message); };
				if (element.getAttribute('data-sm-confirm')) {
					sm.confirm(sm.text(element.getAttribute('data-sm-confirm')), run);
				} else {
					run();
				}
			});
		});

		/* Interrupteurs : data-sm-toggle (info), data-sm-on / data-sm-off (actions) */
		sm.qa('[data-sm-toggle]').forEach(function (element) {
			var button = element.querySelector('.sm-toggle-btn');
			if (!button) {
				return;
			}
			button.addEventListener('click', function () {
				var active = element.classList.contains('sm-active');
				sm.exec(element.getAttribute(active ? 'data-sm-off' : 'data-sm-on'));
			});
		});

		/* Sections repliables et changement de panneau */
		sm.qa('.sm-section-title').forEach(function (title) {
			title.addEventListener('click', function () {
				title.closest('.sm-section').classList.toggle('sm-collapsed');
			});
		});
		sm.qa('[data-sm-show-panel]').forEach(function (element) {
			element.addEventListener('click', function () {
				sm.flag('panel', element.getAttribute('data-sm-show-panel'));
			});
		});
	}

	/* ====================================================================== Travail en cours (parts/job.html) */
	function setupJob(sm) {
		sm.on('progress', function (value) {
			var percent = Math.max(0, Math.min(100, (parseFloat(value) || 0) * 100));
			sm.qa('.sm-progress-bar').forEach(function (bar) {
				bar.style.width = percent.toFixed(1) + '%';
			});
		});
	}

	/* ====================================================================== Alimentation externe (parts/power.html) */
	function setupPower(sm) {
		var power = sm.data.power || {};
		sm.flag('power', (power.status || power.on || power.off) ? '1' : '0');
		var onButton = sm.q('.sm-power-on');
		var offButton = sm.q('.sm-power-off');
		if (!power.status) {
			// sans retour d'état : les deux boutons restent visibles
			[onButton, offButton].forEach(function (button) { button.classList.remove('sm-on', 'sm-off'); });
			sm.qa('.sm-power-state').forEach(function (node) { node.style.display = 'none'; });
		}
		onButton.style.display = power.on ? '' : 'none';
		offButton.style.display = power.off ? '' : 'none';
		onButton.addEventListener('click', function () {
			jeedom.cmd.execute({id: power.on.id});
		});
		offButton.addEventListener('click', function () {
			var status = String(sm.state.printStatus || '').toUpperCase();
			if (status === 'RUNNING' || status === 'PAUSED') {
				sm.notify(sm.text('powerOffRunning'), 'danger');
				return;
			}
			jeedom.cmd.execute({id: power.off.id});
		});
		sm.watch('_power', power.status);
	}

	/* ====================================================================== Panneau des fichiers (parts/files.html)
	   La liste et les boutons ne sont mis à jour que lorsque le panneau est affiché. */
	function setupFiles(sm) {
		var files = [];
		var selected = null;
		var dirty = false;

		function parse(value) {
			try {
				// les anciennes versions remplaçaient les guillemets par '!!
				var list = JSON.parse(String(value || '[]').replace(/'!!/g, '"'));
				return Array.isArray(list) ? list : [];
			} catch (error) {
				return [];
			}
		}
		function current() {
			for (var i = 0; i < files.length; i++) {
				if (files[i].name === selected) {
					return files[i];
				}
			}
			return null;
		}
		function enable(selector, enabled) {
			sm.qa(selector).forEach(function (button) {
				if (enabled) {
					button.removeAttribute('disabled');
				} else {
					button.setAttribute('disabled', 'disabled');
				}
			});
		}
		function refreshButtons() {
			var file = current();
			var ready = !!file && String(sm.state.statusconnect) === '1' && String(sm.state.printStatus || '').toUpperCase() === 'IDLE';
			enable('.sm-file-delete, .sm-file-download', !!file);
			enable('.sm-file-start', ready && sm.isFileCompatible(file));
			enable('.sm-file-send', ready);
			enable('.sm-file-resume', !!file && sm.canResume(file));
		}
		function showDetails() {
			var file = current() || {};
			sm.qa('[data-sm-file]').forEach(function (node) {
				var key = node.getAttribute('data-sm-file');
				var value = file[key];
				if (key === 'time' && value !== undefined && value !== 'unknown') {
					value = sm.formatDuration(value);
				}
				node.textContent = (value === undefined || value === null) ? '' : String(value);
			});
		}
		function render() {
			var tbody = sm.q('.sm-filelist tbody');
			if (!tbody) {
				return;
			}
			if (!current()) {
				selected = null;
			}
			var fragment = document.createDocumentFragment();
			files.forEach(function (file) {
				var row = document.createElement('tr');
				['name', 'size', 'date', 'type'].forEach(function (key) {
					var cell = document.createElement('td');
					cell.textContent = (file[key] === undefined || file[key] === 'unknown') ? '' : String(file[key]);
					row.appendChild(cell);
				});
				if (file.name === selected) {
					row.classList.add('sm-selected');
				}
				row.addEventListener('click', function () {
					selected = (selected === file.name) ? null : file.name;
					render();
				});
				fragment.appendChild(row);
			});
			tbody.textContent = '';
			tbody.appendChild(fragment);
			showDetails();
			refreshButtons();
		}
		function isVisible() {
			var root = sm.root();
			return !!root && root.getAttribute('data-sm-panel') === 'files';
		}
		function update() {
			if (!isVisible()) {
				return;
			}
			if (dirty) {
				dirty = false;
				render();
			} else {
				refreshButtons();
			}
		}
		function post(action, extra, onSuccess) {
			var form = new FormData();
			form.append('action', action);
			form.append('id', sm.data.eqId);
			Object.keys(extra || {}).forEach(function (key) {
				form.append(key, extra[key]);
			});
			fetch(AJAX_URL, {method: 'POST', body: form, credentials: 'same-origin'})
				.then(function (response) { return response.json(); })
				.then(function (answer) {
					if (answer.state !== 'ok') {
						sm.notify(answer.result, 'danger');
						return;
					}
					if (onSuccess) {
						onSuccess(answer.result);
					}
				})
				.catch(function (error) {
					console.error(error);
					sm.notify(sm.text('uploadError'), 'danger');
				});
		}
		function transfer(logicalId) {
			var file = current();
			if (!file) {
				return;
			}
			sm.exec(logicalId, file.name);
			sm.qa('.sm-transfer-msg').forEach(function (node) { node.textContent = sm.text('transfer'); });
			enable('.sm-file-start, .sm-file-send', false);
		}

		sm.on('filelist', function (value) {
			files = parse(value);
			dirty = true;
			update();
		});
		sm.on('*', function (value, options, logicalId) {
			if (logicalId !== 'filelist' && isVisible()) {
				refreshButtons();
			}
		});
		// après l'écouteur de setupControls : le panneau est déjà affiché
		sm.qa('[data-sm-show-panel="files"]').forEach(function (element) {
			element.addEventListener('click', update);
		});

		sm.q('.sm-file-start').addEventListener('click', function () { transfer('start'); });
		sm.q('.sm-file-send').addEventListener('click', function () { transfer('sendfile'); });
		sm.q('.sm-file-download').addEventListener('click', function () {
			var file = current();
			if (!file) {
				return;
			}
			var link = document.createElement('a');
			link.href = AJAX_URL + '?action=download&id=' + encodeURIComponent(sm.data.eqId) + '&file=' + encodeURIComponent(file.name);
			link.setAttribute('download', file.name);
			document.body.appendChild(link);
			link.click();
			link.remove();
		});
		sm.q('.sm-file-delete').addEventListener('click', function () {
			var file = current();
			if (!file) {
				return;
			}
			sm.confirm(sm.text('confirmDelete') + ' ' + file.name, function () {
				post('delete', {file: file.name}, function () {
					selected = null;
				});
			});
		});
		sm.q('.sm-file-resume').addEventListener('click', function () {
			var file = current();
			if (!file) {
				return;
			}
			post('reprise', {
				file: file.name,
				line: sm.state.currentLine || 0,
				percent: ((parseFloat(sm.state.progress) || 0) * 100).toFixed(2)
			}, function () {
				sm.notify(sm.text('resumeOk'), 'success');
			});
		});
		sm.q('.sm-upload').addEventListener('change', function (event) {
			var input = event.target;
			if (!input.files || input.files.length === 0) {
				return;
			}
			post('upload', {file: input.files[0]}, function () {
				sm.notify(sm.text('uploadOk'), 'success');
			});
			input.value = '';
		});
	}

	/* ====================================================================== Déplacements et console G-code (parts/axes.html) */
	function setupAxes(sm) {
		/* Vitesse et distance choisies dans le panneau (utilisables par le type de machine) */
		sm.jogSpeed = function () {
			var slider = sm.q('.sm-speed');
			return slider ? slider.value : '3000';
		};
		sm.jogDistance = function () {
			var checked = sm.q('input[name="sm-distance-' + sm.uid + '"]:checked');
			return checked ? checked.value : '1';
		};
		sm.q('.sm-speed').addEventListener('input', function (event) {
			sm.q('.sm-speed-value').textContent = event.target.value;
		});
		sm.qa('[data-sm-jog]').forEach(function (button) {
			button.addEventListener('click', function () {
				var lines = [];
				var tool = button.getAttribute('data-sm-tool');
				if (tool !== null) {
					lines.push('T' + tool);
				}
				lines.push('G91');
				lines.push('G1 F' + sm.jogSpeed() + ' ' + button.getAttribute('data-sm-jog') + button.getAttribute('data-sm-dir') + sm.jogDistance());
				lines.push('G90');
				sm.gcode(lines);
			});
		});
		sm.q('.sm-home').addEventListener('click', function () {
			sm.gcode('G28');
		});
		sm.q('.sm-console-send').addEventListener('click', function () {
			var input = sm.q('.sm-console-input');
			if (input.value.trim() !== '') {
				sm.gcode(input.value.trim());
				input.value = '';
			}
		});
	}

	/* ====================================================================== Snapmaker 2.0 (snapmaker2.html) */
	function setupSnapmaker2(sm) {
		// headType renvoyé par l'imprimante => famille d'outil
		var TOOLS = {'1': '3dp', '2': 'cnc', '3': 'laser', '4': 'laser', '5': '3dp2', '6': 'laser', '7': 'laser'};
		function tool() {
			return TOOLS[String(sm.state.headType)] || '';
		}
		function updateFlags() {
			var current = tool();
			sm.flag('tool', current);
			sm.flag('extruder', current === '3dp' ? '1' : '0');
			sm.flag('dual', current === '3dp2' ? '1' : '0');
			sm.flag('rotary', sm.truthy(sm.state.rotaryModule) ? '1' : '0');
			sm.flag('enclosure', (sm.truthy(sm.state.hasEnclosure) || sm.truthy(sm.state.enclosure)) ? '1' : '0');
			// déplacements manuels uniquement imprimante connectée et au repos
			var axes = String(sm.state.statusconnect) === '1' && String(sm.state.printStatus || '').toUpperCase() === 'IDLE';
			sm.flag('axes', axes ? '1' : '0');
			var root = sm.root();
			if (!axes && root && root.getAttribute('data-sm-panel') === 'axes') {
				sm.flag('panel', 'menu');
			}
		}
		['headType', 'rotaryModule', 'hasEnclosure', 'enclosure', 'statusconnect', 'printStatus'].forEach(function (logicalId) {
			sm.on(logicalId, updateFlags);
		});
		sm.flag('resume', '1');

		// "pause si porte ouverte" : isDoorEnabled (caisson) ou stopIfEnclosureDoorOpen (état)
		function updateDoorPause() {
			var value = sm.state.isDoorEnabled;
			if (value === undefined || value === null || value === '') {
				value = sm.state.stopIfEnclosureDoorOpen;
			}
			sm.set('_doorPause', value);
		}
		sm.on('isDoorEnabled', updateDoorPause);
		sm.on('stopIfEnclosureDoorOpen', updateDoorPause);

		/* Compatibilité d'un fichier (en-tête Luban) avec l'outil monté */
		sm.isFileCompatible = function (file) {
			var type = String(file.type || 'unknown').toLowerCase();
			var toolHead = String(file.tool || 'unknown');
			var current = tool();
			var rotaryOk = (file.rotate === undefined || file.rotate === 'unknown' || sm.truthy(file.rotate) === sm.truthy(sm.state.rotaryModule));
			if (type === '3dp') {
				if (toolHead === 'dualExtruderToolheadForSM2') {
					return current === '3dp2';
				}
				return toolHead === 'unknown' || current === '3dp' || current === '3dp2';
			}
			if (type === 'laser' || type === 'cnc') {
				return current === type ? rotaryOk : toolHead === 'unknown';
			}
			return true;
		};
		/* Reprise : fichier de la dernière impression 3D, interrompue, imprimante déconnectée */
		sm.canResume = function (file) {
			var printFile = file.tool === 'singleExtruderToolheadForSM2' || file.tool === 'dualExtruderToolheadForSM2';
			return printFile && String(sm.state.statusconnect) !== '1' && file.name === sm.state.fileName &&
				(parseFloat(sm.state.progress) || 0) < 1 && (parseInt(sm.state.currentLine, 10) || 0) > 0;
		};

		/* Puissance laser / CNC et origine de travail */
		var range = sm.q('.sm-power-range');
		range.addEventListener('input', function () {
			sm.q('.sm-power-value').textContent = range.value;
		});
		sm.q('.sm-power-apply').addEventListener('click', function () {
			if (tool() === 'laser') {
				sm.gcode('M3 P' + range.value + ' S' + Math.round(range.value * 2.55));
			} else if (tool() === 'cnc') {
				sm.gcode('M3 P' + range.value);
			}
		});
		sm.q('.sm-power-stop').addEventListener('click', function () {
			sm.gcode('M5');
		});
		sm.qa('[data-sm-origin-set]').forEach(function (button) {
			button.addEventListener('click', function () {
				var axis = button.getAttribute('data-sm-origin-set');
				sm.gcode(['G90', axis === 'home' ? 'G92 X0 Y0 Z0 B0' : 'G92 ' + axis + '0']);
			});
		});
		sm.qa('[data-sm-origin-go]').forEach(function (button) {
			button.addEventListener('click', function () {
				var axis = button.getAttribute('data-sm-origin-go');
				sm.gcode(['G90', (axis === 'home' ? 'G0 X0 Y0 Z0 B0' : 'G0 ' + axis + '0') + ' F' + sm.jogSpeed()]);
			});
		});
	}

	/* ====================================================================== Snapmaker U1 (u1.html) */
	function setupU1(sm) {
		sm.flag('extruder', '1'); // E : tête active
		sm.flag('dual', '0');
		sm.flag('rotary', '0');
		sm.flag('klippy', '');

		function updateAxes() {
			// Klipper accepte les déplacements imprimante au repos ou en pause
			var status = String(sm.state.printStatus || '').toUpperCase();
			var axes = String(sm.state.statusconnect) === '1' && status !== 'RUNNING';
			sm.flag('axes', axes ? '1' : '0');
			var root = sm.root();
			if (!axes && root && root.getAttribute('data-sm-panel') === 'axes') {
				sm.flag('panel', 'menu');
			}
		}
		sm.on('statusconnect', updateAxes);
		sm.on('printStatus', updateAxes);
		sm.on('klippyState', function (value) {
			sm.flag('klippy', String(value || ''));
		});
		sm.on('activeExtruder', function (value) {
			sm.qa('.sm-tool').forEach(function (node) {
				node.classList.toggle('sm-tool-active', node.getAttribute('data-sm-toolhead') === String(parseInt(value, 10)));
			});
		});
		[1, 2, 3, 4].forEach(function (index) {
			sm.on('filamentColor' + index, function (value) {
				sm.qa('[data-sm-color="filamentColor' + index + '"]').forEach(function (node) {
					node.style.backgroundColor = /^#[0-9a-fA-F]{6}$/.test(String(value)) ? String(value) : 'transparent';
				});
			});
			sm.on('filamentDetected' + index, function (value) {
				var tool = sm.q('.sm-tool[data-sm-toolhead="' + index + '"]');
				if (tool) {
					tool.classList.toggle('sm-no-filament', String(value) !== '' && !sm.truthy(value));
				}
			});
		});
		sm.isFileCompatible = function (file) {
			return /\.gcode$/i.test(String(file.name || ''));
		};
	}

	/* ====================================================================== Démarrage */
	var TYPES = {snapmaker2: setupSnapmaker2, u1: setupU1};

	function start(element) {
		var uid = element.getAttribute('data-eqLogic_uid');
		var sm = widgets[uid] = createWidget(element);
		element.smStarted = true;
		[setupControls, setupJob, setupPower, setupFiles, setupAxes, TYPES[sm.data.type]].forEach(function (setup) {
			try {
				if (setup) {
					setup(sm);
				}
			} catch (error) {
				console.error('snapmaker', error);
			}
		});
		var keys = Object.keys(sm.infos);
		keys.forEach(function (key) {
			jeedom.cmd.addUpdateFunction(sm.infos[key].id, dispatch);
		});
		keys.forEach(function (key) {
			var cmd = sm.infos[key];
			sm.set(key, cmd.value, {collectDate: cmd.collectDate, initial: true});
		});
	}

	window.snapmakerWidget = {
		init: function () {
			// Oublie les widgets qui ne sont plus affichés
			Object.keys(widgets).forEach(function (uid) {
				if (!find(uid)) {
					delete widgets[uid];
				}
			});
			document.querySelectorAll('.snapmaker-widget').forEach(function (element) {
				if (!element.smStarted) {
					start(element);
				}
			});
		}
	};
	window.snapmakerWidget.init();
})();
