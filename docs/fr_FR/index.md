# Plugin Snapmaker

Le plugin Snapmaker permet de piloter une ou plusieurs imprimantes Snapmaker depuis Jeedom :

- suivre l'état de l'imprimante (connexion, travail en cours, avancement, températures, modules...) ;
- stocker les fichiers d'impression sur Jeedom, les envoyer à l'imprimante et lancer un travail ;
- régler les consignes (températures, vitesse, décalage Z...), déplacer les axes, envoyer du G-code ;
- couper l'alimentation de l'imprimante en fin de travail (avec une prise connectée) ;
- reprendre une impression 3D interrompue (Snapmaker 2.0, fonctionnalité expérimentale).

## Machines prises en charge

| Type | Modèles | Communication |
| --- | --- | --- |
| **Snapmaker 2.0 (série A)** | A150, A250, A350 et variantes T, modules impression 3D (1 ou 2 buses), laser, CNC, caisson, module rotatif | API HTTP Snapmaker, port 8080, jeton validé sur l'écran de l'imprimante |
| **Snapmaker U1 (Klipper)** | U1 (changeur d'outils 4 têtes) | API Moonraker, port 7125 |

Chaque type a ses propres commandes et son propre widget.

## Prérequis et installation

- Jeedom 4.4 ou supérieur.
- Dépendance : `python3-requests`, installée automatiquement par Jeedom (bloc **Dépendances** de la page du plugin).
- Jeedom et les imprimantes doivent être sur le même réseau. Une adresse IP fixe (bail DHCP réservé) est recommandée pour chaque imprimante.

## Configuration du plugin

Page **Plugins → Gestion des plugins → Snapmaker** :

- **Port du démon** (12100 par défaut) : port TCP local utilisé par Jeedom pour envoyer les commandes au démon. Il doit être libre. Un seul port est utilisé, quel que soit le nombre d'imprimantes.
- **Cycle d'envoi vers Jeedom** (0,5 s par défaut) : le démon regroupe les valeurs de toutes les imprimantes et les transmet à Jeedom à ce rythme.

Le démon redémarre automatiquement quand l'une de ces valeurs change.

### Un seul démon pour toutes les imprimantes

Le plugin utilise un démon unique (`snapmakerd`). Dans ce démon, chaque imprimante a ses propres tâches :

- une tâche de connexion et d'interrogation de l'état ;
- une file de commandes, exécutées dans l'ordre d'arrivée.

Une opération longue, comme l'envoi d'un gros fichier vers une imprimante, n'occupe que la file de cette imprimante. Les autres imprimantes continuent d'être interrogées et pilotées normalement. Pendant un envoi, l'interrogation de l'imprimante concernée continue elle aussi.

Le démon ne transmet à Jeedom que les valeurs qui ont changé, plus un envoi complet toutes les 5 minutes.

## Ajouter une imprimante

1. Sur la page du plugin, cliquez sur la carte **Ajouter** correspondant au type de votre machine (*Ajouter Snapmaker 2.0* ou *Ajouter Snapmaker U1*).
2. Donnez un nom à l'équipement.
3. Renseignez les paramètres puis sauvegardez.

> **Le type de machine est choisi à la création et ne peut plus être modifié** : les commandes et le widget en dépendent. Pour un autre type de machine, créez un nouvel équipement.

Paramètres de l'imprimante :

- **Adresse IP** : adresse IP (ou nom d'hôte) de l'imprimante.
- **Jeton** (Snapmaker 2.0 uniquement) : rempli automatiquement à la première connexion. Le bouton gomme le réinitialise. Sauvegardez ensuite et reconnectez l'imprimante pour demander une nouvelle autorisation.

Alimentation externe (optionnel), si l'imprimante est branchée sur une prise connectée :

- **Etat de la prise** : commande info (0 ou 1) de la prise.
- **Commande "on"** / **Commande "off"** : commandes action de la prise. La commande "off" sert aussi à l'arrêt automatique.

La duplication d'un équipement conserve le type de machine mais pas le jeton.

## Première connexion

### Snapmaker 2.0

1. Allumez l'imprimante puis cliquez sur **Connecter** dans le widget.
2. Le widget affiche *Validez la connexion sur l'écran de l'imprimante* : acceptez la demande sur l'écran tactile.
3. Le jeton est enregistré automatiquement. Les connexions suivantes ne demandent plus de validation.

Si l'imprimante refuse le jeton enregistré (après une réinitialisation par exemple), le plugin redemande automatiquement une autorisation.

### Snapmaker U1

L'API Moonraker de l'imprimante doit être joignable sur le port 7125. Cliquez sur **Connecter** : aucune validation n'est nécessaire.

## Le widget

Trois panneaux, accessibles par les icônes en bas à droite du widget :

- **Menu** : état et réglages de l'imprimante, par sections repliables (cliquez sur le titre d'une section).
- **Fichiers** : fichiers stockés sur Jeedom.
- **Axes** : déplacements manuels et console G-code. Ce panneau est disponible quand l'imprimante est connectée et au repos (en pause aussi pour la U1).

L'icône en haut à droite du widget rafraîchit la liste des fichiers.

### Section Imprimante (commune)

- Connexion / déconnexion et auto-reconnexion.
- Statut de l'imprimante.
- Pendant un travail : pause, reprise, arrêt (avec confirmation), fichier en cours, avancement, temps écoulé et restant.
- Consignes de vitesse et de décalage Z. Réglez la valeur avec **-** / **+** (ou saisissez-la), puis validez avec le bouton vert.

### Snapmaker 2.0

- **Modules** : outil monté, caisson, module rotatif, bouton d'arrêt d'urgence, purificateur d'air.
- **Outil** : affichage adapté à l'outil monté.
  - Impression 3D : températures et consignes du plateau et de la buse (ou des 2 buses), filament, chargement / déchargement.
  - Laser : caméra, puissance, longueur focale, erreurs.
- **Caisson** (si présent) : lumière, ventilation, pause si la porte est ouverte, état de la porte.
- **Axes** : X, Y, Z, extrudeur(s), axe B si le module rotatif est présent. Pour le laser et la CNC : réglage de la puissance (10 à 50 %), définition de l'origine de travail et retour à cette origine.

### Snapmaker U1

- **Têtes** : pour chacune des 4 têtes (T0 à T3), température et consigne, type et couleur du filament, alerte si aucun filament n'est détecté. Un bouton active la tête ; la tête active est encadrée.
- Plateau : température et consigne. Chargement / déchargement du filament (macros `LOAD_FILAMENT` / `UNLOAD_FILAMENT` du firmware).
- **Caisson** : température, lumière, vitesse du ventilateur de pièce et du ventilateur du caisson.
- Couche en cours / nombre de couches pendant un travail.
- Un bandeau rouge signale un état anormal de Klipper (arrêt d'urgence, erreur...).

### Alimentation (commune)

Si une prise connectée est configurée : état de la prise, boutons **Alimenter** / **Couper**. La coupure est refusée pendant un travail.

## Fichiers

- **Ajouter un fichier** : envoi d'un fichier sur Jeedom (500 Mo maximum). Formats acceptés : `.gcode`, `.nc`, `.cnc` (Snapmaker 2.0) et `.gcode` (U1).
- Sélectionnez un fichier dans la liste pour voir ses informations, lues dans l'en-tête du fichier : durée estimée, nombre de lignes, type, outil, axe rotatif.
- **Démarrer** : envoie le fichier à l'imprimante et lance le travail. Ce bouton est actif seulement si l'imprimante est connectée, au repos et si le fichier correspond à l'outil monté (Snapmaker 2.0).
- **Envoyer à l'imprimante** : copie le fichier sur l'imprimante sans lancer le travail.
- **Télécharger** / **Supprimer**.

Les fichiers sont stockés dans le répertoire `data/` du plugin. Ils ne sont accessibles qu'aux utilisateurs connectés à Jeedom.

### Reprise d'une impression interrompue (Snapmaker 2.0, expérimental)

Après une coupure (de courant par exemple) pendant une impression 3D :

1. Ne touchez pas aux axes de l'imprimante, pour ne pas décaler la reprise.
2. Le fichier imprimé doit toujours être dans la liste et l'imprimante doit être **déconnectée** de Jeedom.
3. Sélectionnez ce fichier puis cliquez sur **Reprise**.
4. Le plugin crée le fichier `reprise_<nom du fichier>`. Celui-ci rétablit les températures (en attendant la chauffe), l'extrusion et la hauteur de la couche interrompue, puis reprend à la ligne où l'impression s'est arrêtée.
5. Connectez l'imprimante et lancez le fichier `reprise_...`. Surveillez le début de la reprise.

## Auto-reconnexion et arrêt automatique

- **Auto-reconnexion** : si elle est activée, Jeedom relance la connexion chaque minute tant que l'imprimante est déconnectée (imprimante éteinte puis rallumée, coupure réseau...).
- **Arrêt automatique** (section Alimentation, pendant un travail) : à la fin du travail, Jeedom déconnecte l'imprimante puis la coupe avec la commande "off" de la prise. L'option se désactive ensuite d'elle-même.

## Commandes

Les commandes action de sous-type *message* attendent une valeur dans le champ message. Pour les scénarios :

- `start` et `sendfile` : nom du fichier (tel qu'il apparaît dans la liste) ;
- consignes : la valeur seule, sans unité (`210`, `0.05`...).

Certaines actions sont refusées selon le statut de l'imprimante, indiqué dans la colonne *Condition* (`IDLE` au repos, `RUNNING` en travail, `PAUSED` en pause). Un refus est signalé par le code 5 dans `returnstatus`.

Les commandes créées par une ancienne version gardent leur nom ; les noms ci-dessous sont ceux des nouveaux équipements.

### Commandes communes

| Info | Nom | Valeur |
| --- | --- | --- |
| `statusconnect` | Statut connexion | 0 déconnectée, 1 connectée, 2 attente de validation |
| `printStatus` | Statut impression | `IDLE`, `RUNNING`, `PAUSED`... |
| `autoconnect` | Auto-reconnexion | 0 / 1 |
| `autoshutdown` | Arrêt automatique | 0 / 1 |
| `returnstatus` | Retour de commande | `<commande> : <code>`, voir ci-dessous |
| `filelist` | Liste des fichiers | JSON |
| `fileName` | Fichier en cours | texte |
| `progress` | Avancement | numérique, de 0 à 1 |
| `elapsedTime` | Temps écoulé | numérique (s) |
| `remainingTime` | Temps restant | numérique (s) |
| `estimatedTime` | Durée estimée | numérique (s) |
| `heatedBedTemperature` | Température plateau | numérique (°C) |
| `heatedBedTargetTemperature` | Consigne plateau | numérique (°C) |
| `offsetZ` | Décalage Z | numérique (mm) |
| `homed` | Origine faite | `true` / `false` |
| `led` | Lumière | 0 à 100 |

| Action | Nom | Sous-type | Condition |
| --- | --- | --- | --- |
| `refresh` | Rafraichir (liste des fichiers) | other | |
| `connect` / `disconnect` | Connecter / Déconnecter | other | |
| `setautoconnect` / `unsetautoconnect` | Activer / désactiver l'auto-reconnexion | other | |
| `setautoshutdown` / `unsetautoshutdown` | Activer / désactiver l'arrêt automatique | other | |
| `start` | Démarrer un fichier | message | si IDLE |
| `sendfile` | Envoyer un fichier | message | si IDLE |
| `pause` | Pause | other | si RUNNING |
| `resume` | Reprendre | other | si PAUSED |
| `stop` | Arrêter | other | sauf IDLE |
| `reload` / `unload` | Charger / décharger le filament | other | sauf RUNNING |
| `settempbed` | Régler la consigne plateau | message | |
| `setzoffset` | Régler le décalage Z | message | |
| `setlight` / `unsetlight` | Allumer / éteindre la lumière | other | |

### Snapmaker 2.0

| Info | Nom | Valeur |
| --- | --- | --- |
| `headType` | Type de tête | 1 impression 3D, 2 CNC, 3/4/6/7 laser, 5 impression 3D 2 buses |
| `toolHead` | Outil | texte |
| `hasEnclosure` | Caisson présent | `true` / `false` |
| `nozzleTemperature` / `nozzleTargetTemperature` | Température / consigne buse | numérique (°C) |
| `nozzleTemperature1` / `nozzleTargetTemperature1` | Température / consigne buse 1 | numérique (°C) |
| `nozzleTemperature2` / `nozzleTargetTemperature2` | Température / consigne buse 2 | numérique (°C) |
| `isFilamentOut` | Filament absent | `true` / `false` |
| `saveworkSpeed` | Vitesse de travail | numérique (%), dernière consigne envoyée |
| `totalLines` / `currentLine` | Nombre de lignes / ligne en cours | numérique |
| `laserCamera`, `laserPower`, `laserFocalLength`, `laser10WErrorState` | Module laser | texte |
| `enclosure`, `rotaryModule`, `emergencyStopButton`, `airPurifier` | Modules présents | `true` / `false` |
| `isEnclosureDoorOpen`, `doorSwitchCount`, `stopIfEnclosureDoorOpen`, `isReady`, `isDoorEnabled` | Caisson | texte |
| `fan` | Ventilation caisson | 0 / 1 |

| Action | Nom | Sous-type | Condition |
| --- | --- | --- | --- |
| `execcomande` | Envoyer une commande G-code | message | si IDLE |
| `settempnozzle` | Régler la consigne buse | message | |
| `settempnozzle1` / `settempnozzle2` | Régler la consigne buse 1 / 2 | message | |
| `setspeed` | Régler la vitesse de travail | message | |
| `setfan` / `unsetfan` | Allumer / éteindre la ventilation | other | |
| `setpauseifopen` / `unsetpauseifopen` | Activer / désactiver la pause porte ouverte | other | |

### Snapmaker U1

| Info | Nom | Valeur |
| --- | --- | --- |
| `klipperState` | État Klipper de l'impression | `standby`, `printing`, `paused`, `complete`, `cancelled`, `error` |
| `klippyState` | État Klipper | `ready`, `startup`, `shutdown`, `error` |
| `currentLayer` / `totalLayers` | Couche en cours / nombre de couches | numérique |
| `activeExtruder` | Tête active | numérique, 1 à 4 (1 = T0) |
| `nozzleTemperature1` à `4` | Température buse 1 à 4 | numérique (°C) |
| `nozzleTargetTemperature1` à `4` | Consigne buse 1 à 4 | numérique (°C) |
| `filamentType1` à `4` | Filament tête 1 à 4 | texte (PLA, PETG...) |
| `filamentColor1` à `4` | Couleur filament tête 1 à 4 | `#RRGGBB` |
| `filamentDetected1` à `4` | Filament détecté tête 1 à 4 | `true` / `false` |
| `chamberTemperature` | Température caisson | numérique (°C) |
| `speedFactor` | Vitesse | numérique (%) |
| `fanSpeed` | Ventilateur pièce | numérique (%) |
| `chamberFanSpeed` | Ventilateur caisson | numérique (%) |

| Action | Nom | Sous-type | Condition |
| --- | --- | --- | --- |
| `execcomande` | Envoyer une commande G-code | message | sauf RUNNING |
| `settempnozzle1` à `4` | Régler la consigne buse 1 à 4 | message | |
| `selecttool` | Sélectionner la tête (1 à 4) | message | sauf RUNNING |
| `setspeed` | Régler la vitesse (%) | message | |
| `setfanspeed` | Régler le ventilateur pièce (0 à 100 %) | message | |
| `setchamberfan` | Régler le ventilateur caisson (0 à 100 %) | message | |

### Codes de retour (`returnstatus`)

La commande `returnstatus` prend la valeur `<commande> : <code>` après chaque action. Le widget affiche une notification correspondante.

| Code | Signification |
| --- | --- |
| 200 à 299 | Succès (code HTTP renvoyé par l'imprimante) |
| 1 | Fichier introuvable sur Jeedom |
| 2 | Format de fichier non supporté ou envoi refusé |
| 3 | Commande non reconnue par ce type d'imprimante |
| 4 | Imprimante non connectée |
| 5 | Commande refusée par Jeedom dans l'état actuel de l'imprimante |
| 6 | Erreur de communication avec l'imprimante |
| autre | Erreur renvoyée par l'imprimante (code HTTP) |

## Informations

- La calibration et la mise à jour du firmware ne sont pas disponibles dans le plugin : faites-les depuis l'écran de l'imprimante.
- Le laser et la CNC peuvent être activés depuis le panneau Axes jusqu'à 50 % de leur puissance. Pour le laser, ne l'activez qu'à proximité de la machine, sur une durée courte et avec les protections adéquates.
- Snapmaker 2.0 : une impression ne démarre pas si le capteur de filament n'en détecte pas. En cas de souci avec le capteur, la commande G-code `M412 S0` le désactive et `M412 S1` le réactive. S'il est désactivé, prévoyez assez de filament.
- Plugin testé sur une Snapmaker 2.0 A350T avec les modules impression 3D, laser 1,6 W et 20 W, CNC et caisson. Les modèles similaires devraient fonctionner.

## Dépannage

- **Le démon ne démarre pas** : consultez le log `snapmakerd`.
  - *Network communication issues* : le démon n'arrive pas à joindre Jeedom ; vérifiez la configuration réseau de Jeedom (accès interne).
  - Erreur de socket : le port du démon est déjà utilisé ; choisissez-en un autre dans la configuration du plugin.
- **L'imprimante ne se connecte pas** : vérifiez l'adresse IP et que l'imprimante est allumée et joignable depuis Jeedom (port 8080 pour la Snapmaker 2.0, 7125 pour la U1). Les logs `snapmaker` (Jeedom) et `snapmakerd` (démon) détaillent chaque tentative ; passez le plugin en niveau *debug* pour plus de détails.
- **Snapmaker 2.0 : la validation ne s'affiche pas sur l'écran** : réinitialisez le jeton dans l'équipement, sauvegardez puis reconnectez.

Pour toute question ou suggestion, ouvrez une issue sur le GitHub du plugin : https://github.com/vampi62/jeedom_snapmaker ou passez par le forum Jeedom Community : https://community.jeedom.com/

## Pour les développeurs

### Organisation du code

| Élément | Rôle |
| --- | --- |
| `core/config/machines/common.json` | Commandes communes à tous les types |
| `core/config/machines/<type>.json` | Définition d'un type : libellé, image, widget, extensions de fichiers, commandes |
| `core/class/snapmaker.class.php` | Équipement : création des commandes, démon, callback, fichiers, widget |
| `core/php/snapmaker.inc.php` | Callback du démon (protégé par la clé API) |
| `core/ajax/snapmaker.ajax.php` | Fichiers : envoi, suppression, téléchargement, reprise |
| `core/template/dashboard/<type>.html` | Widget d'un type de machine |
| `core/template/dashboard/parts/*.html` | Fragments communs des widgets : socle JS/CSS, connexion, travail en cours, alimentation, fichiers, axes, barre de navigation |
| `resources/snapmakerd/snapmakerd.py` | Démon : socket unique, répartition des messages par imprimante |
| `resources/snapmakerd/machines/<type>.py` | Communication avec un type de machine |

### Définition des commandes (`core/config/machines/*.json`)

Chaque commande est décrite par `logicalId`, `name` (écrit `{{Nom}}`, voir *Traductions*), `type` (`info` / `action`) et `subType`. Clés optionnelles :

- `unit` ; `visible` (`false` pour masquer la commande à la création) ; `repeatEvent` (répéter les événements identiques) ;
- `daemon` : commande transmise au démon (méthode `cmd_<daemon>` de la classe Python) ;
- `params` : paramètres fixes transmis au démon (ex. `{"tool": 2}`) ; `value` : valeur fixe (sinon le message, le slider ou le select de la commande) ;
- `requireStatus` / `forbidStatus` : statuts (`printStatus`) pour lesquels l'action est autorisée / refusée ;
- `file` : la valeur est un nom de fichier du répertoire `data/` de l'imprimante ;
- `storeInfo` : la valeur envoyée est aussi enregistrée dans cette commande info ;
- `local` : action traitée par Jeedom sans le démon (`refreshFiles`, ou `setInfo` avec `info` et `value`).

Les commandes manquantes sont créées à chaque sauvegarde de l'équipement. Le type et le sous-type des commandes existantes sont mis à jour.

### Ajouter un type de machine

1. Créer `core/config/machines/<type>.json` (libellé, image, `widget`, `fileExtensions`, commandes).
2. Créer le widget `core/template/dashboard/<widget>.html` en assemblant les fragments communs (`#part:core#`, `#part:connection#`, `#part:job#`, `#part:power#`, `#part:files#`, `#part:axes#`, `#part:footer#` en dernier).
3. Créer `resources/snapmakerd/machines/<type>.py` : une classe héritant de `Machine` avec `TYPE`, `DEFAULT_PORT`, `open_session()`, `poll()` (dict `{logicalId: valeur}`) et les méthodes `cmd_<commande>(value, params)`. La déclarer dans `machines/__init__.py`.

### Traductions

Le plugin utilise le mécanisme de traduction de Jeedom : aucun texte affiché n'est écrit en dur.

- PHP : `__('Texte', __FILE__)` ;
- pages, JS du desktop et templates de widget : `{{Texte}}` ;
- textes utilisés par le JS d'un widget : placés dans un élément caché (`<span data-sm-text="clé">{{Texte}}</span>` dans `parts/core.html`) et lus avec `sm.text('clé')` : une traduction contenant une apostrophe ne peut pas casser le JS ;
- fichiers de définition `core/config/machines/*.json` : `label`, `description` et `name` sont écrits `{{Texte}}` et traduits avec la clé de leur fichier JSON.

Chaque template et chaque fragment de widget est traduit avec son propre chemin (`loadWidgetTemplate()`). Les fichiers `core/i18n/*.json` sont générés par le workflow GitHub de traduction (push sur la branche `beta`) à partir de ces textes : il n'y a rien à y écrire à la main.

### Protocole entre Jeedom et le démon

- Jeedom vers démon (une ligne JSON par connexion sur le socket local) :
  - `{"apikey", "cmd": "printer_add", "id", "config": {"type", "name", "host", "token", "autoconnect"}}` : ajout ou mise à jour d'une imprimante ;
  - `{"apikey", "cmd": "printer_remove", "id"}` : retrait d'une imprimante ;
  - `{"apikey", "cmd": "<commande>", "id", "value", "params", "config"}` : commande pour une imprimante (`connect` et `disconnect` compris).
- Démon vers Jeedom (callback HTTP) :
  - `{"daemonStarted": "1"}` au démarrage : Jeedom renvoie alors la liste des imprimantes actives ;
  - `{"devices": {"<id>": {"<logicalId>": valeur}}}` : valeurs des commandes info, ou `token` (jeton obtenu par la Snapmaker 2.0).
