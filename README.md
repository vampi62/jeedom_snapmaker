# Plugin Snapmaker pour Jeedom

Pilotez une ou plusieurs imprimantes Snapmaker depuis Jeedom : état de l'imprimante, fichiers stockés sur Jeedom, lancement des travaux, consignes, déplacement des axes, G-code, arrêt automatique de l'alimentation en fin de travail.

La communication se fait directement entre Jeedom et les imprimantes, sur le réseau local. Chaque imprimante devient un équipement Jeedom, avec son widget et ses commandes, utilisables dans vos scénarios.

## Machines prises en charge

- **Snapmaker 2.0 (série A)** : A150 / A250 / A350 et variantes T, modules impression 3D (1 ou 2 buses), laser, CNC, caisson, module rotatif (API HTTP Snapmaker) ;
- **Snapmaker U1** : changeur d'outils 4 têtes sous Klipper (API Moonraker).

Le plugin est testé sur une Snapmaker 2.0 A350T avec les modules impression 3D, laser 1,6 W et 20 W, CNC et caisson. Les modèles similaires devraient fonctionner.

## Fonctionnalités

- **Suivi** : connexion, statut, fichier en cours, avancement, temps écoulé et restant, températures, modules présents.
- **Travaux** : démarrage, pause, reprise et arrêt depuis le widget ou un scénario.
- **Fichiers** : stockage sur Jeedom (`.gcode`, `.nc`, `.cnc` selon la machine), informations lues dans l'en-tête, envoi à l'imprimante avec ou sans lancement.
- **Réglages** : températures, vitesse, décalage Z, lumière, ventilation.
- **Contrôle manuel** : déplacement des axes et console G-code.
- **Snapmaker 2.0** : gestion du caisson (dont la pause à l'ouverture de la porte), puissance laser / CNC et origine de travail, reprise d'une impression interrompue (expérimental).
- **Snapmaker U1** : température, filament et détection de filament pour chacune des 4 têtes, choix de la tête active, couches, état Klipper.
- **Alimentation** : avec une prise connectée, mise sous tension, coupure et arrêt automatique en fin de travail.
- **Auto-reconnexion** : la connexion est relancée tant que l'imprimante est injoignable.

Un seul démon gère toutes les imprimantes, chacune avec sa propre file de commandes : un envoi de fichier long sur une imprimante ne bloque pas les autres.

L'interface est traduite en français, anglais, allemand, espagnol, italien et portugais.

## Prérequis

- Jeedom 4.4 ou supérieur.
- Jeedom et les imprimantes sur le même réseau ; une adresse IP fixe est recommandée pour chaque imprimante.
- La dépendance `python3-requests` est installée par Jeedom.

## Démarrage rapide

1. Installez et activez le plugin, puis lancez l'installation des dépendances et démarrez le démon.
2. Sur la page du plugin, ajoutez un équipement du type de votre machine (*Ajouter Snapmaker 2.0* ou *Ajouter Snapmaker U1*).
3. Renseignez l'adresse IP de l'imprimante et sauvegardez.
4. Cliquez sur **Connecter** dans le widget. Sur une Snapmaker 2.0, validez la demande sur l'écran tactile à la première connexion.

## Documentation et support

- [Documentation complète](docs/fr_FR/index.md) : configuration, widget, liste des commandes, dépannage, informations pour les développeurs.
- [Changelog](docs/fr_FR/changelog.md)
- Questions et suggestions : [issues GitHub](https://github.com/vampi62/jeedom_snapmaker/issues) ou [Jeedom Community](https://community.jeedom.com/).

## Précautions

Le laser et la CNC peuvent être activés à distance, jusqu'à 50 % de leur puissance. N'activez le laser qu'à proximité de la machine, sur une durée courte et avec les protections adéquates. La calibration et la mise à jour du firmware se font depuis l'écran de l'imprimante.

## Licence

Plugin distribué sous licence GNU GPL version 2 ou ultérieure : voir [LICENSE](LICENSE).
