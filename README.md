# Plugin Snapmaker pour Jeedom

Pilotez une ou plusieurs imprimantes Snapmaker depuis Jeedom : état de l'imprimante, fichiers stockés sur Jeedom, lancement des travaux, consignes, déplacement des axes, G-code, arrêt automatique de l'alimentation en fin de travail.

Machines prises en charge :

- **Snapmaker 2.0 (série A)** : A150 / A250 / A350, modules impression 3D (1 ou 2 buses), laser, CNC, caisson (API HTTP Snapmaker) ;
- **Snapmaker U1** : changeur d'outils 4 têtes sous Klipper (API Moonraker).

Un seul démon gère toutes les imprimantes, chacune avec sa propre file de commandes : un envoi de fichier long sur une imprimante ne bloque pas les autres.

Documentation complète : [docs/fr_FR/index.md](docs/fr_FR/index.md) — Changelog : [docs/fr_FR/changelog.md](docs/fr_FR/changelog.md)

Questions et suggestions : [issues GitHub](https://github.com/vampi62/jeedom_snapmaker/issues) ou [Jeedom Community](https://community.jeedom.com/).
