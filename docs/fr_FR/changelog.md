# Changelog plugin snapmaker

>**IMPORTANT**
>
>S'il n'y a pas d'information sur la mise à jour, c'est que celle-ci concerne uniquement de la mise à jour de documentation, de traduction ou de texte.

# 08/12/2026 (beta)

>**IMPORTANT**
>
>Le port du démon se règle désormais dans la configuration du plugin (un seul port pour toutes les imprimantes). La mise à jour reprend automatiquement le port de la première imprimante. Pensez à relancer les dépendances si Jeedom le demande.

- un seul démon pour toutes les imprimantes : chaque imprimante a sa propre file de commandes, un envoi de fichier long ne bloque plus les autres imprimantes ni l'interrogation de l'imprimante concernée
- port et cycle du démon dans la configuration du plugin (et non plus par équipement), redémarrage automatique du démon quand ils changent
- type de machine choisi à la création (un bouton "Ajouter" par type) et non modifiable ensuite
- un widget par type de machine (Snapmaker 2.0 / Snapmaker U1) construit à partir de fragments communs
- prise en charge complète de la Snapmaker U1 : 4 têtes (températures, consignes, filament, tête active), caisson (lumière, ventilateurs, température), couches, état Klipper
- commandes décrites dans des fichiers de définition par type (core/config/machines), températures et temps en commandes numériques avec unité
- le démon ne remonte plus que les valeurs modifiées
- correction : le callback du démon était bloqué par le fichier .htaccess de core/php
- correction : plusieurs widgets snapmaker sur une même page (envoi de fichier vers la mauvaise imprimante)
- correction : désactivation de la pause porte ouverte, sélecteurs de commandes de l'alimentation externe, image des équipements
- correction : reprise d'impression (double buse, attente de la chauffe avant de reprendre)
- sécurité : les fichiers ne sont plus accessibles sans être connecté à Jeedom, noms de fichiers contrôlés (plus de chemin relatif possible)
- confirmation avant l'arrêt d'un travail ou la suppression d'un fichier
- dépendances : seul python3-requests est nécessaire (géré par Jeedom), Jeedom 4.4 minimum
- traductions : tous les textes passent par le mécanisme de Jeedom, y compris les noms des commandes et les types de machine des fichiers de définition (traduits avec la clé de leur fichier JSON)

# 01/09/2024
- suppression des dernières commandes jquery remplacer par des commandes javascript
- traduction automatique 6 langues disponible (fr_FR, en_US, es_ES, de_DE, it_IT, pt_PT)

# 20/04/2024
suppression de la majorité des commande jquery pour les remplacer par des commandes javascript

# 19/01/2024

- type generique appliquer sur les commande pour les app mobile
- les commandes de type action nécessitant un paramètre sont maintenant de type message (start, sendfile, settemp, setspeed, setzoffset) pour les scénarios
    - pour les commandes start et sendfile envoyer le nom du fichier que vous voulez envoyer
    - pour les commandes settemp, setspeed et setzoffset envoyer la valeur que vous voulez appliquer (pas de °C,mm, juste le chiffre)

# 06/01/2024

- ajout des commande pour le module d'impresion 3D avec 2 extrudeur
- ajout de la commande pour les modules de gravure laser (tester avec le module 1600mW), le module 20W n'est pas bien reconnu par l'api de snapmaker
- suppression du cron 30
- image par defaut pour les fichiers et le widget n'est plus bloquant avec les fichier venant d'autre slicer que luban

# 06/09/2023

- notification de retour de commande
- affichage d'un message le temps de l'upload d'un fichier vers l'imprimante

# 30/08/2023

- bouton pour creer un fichier reprise si l'impression a ete interrompu (dans la liste des fichiers, sélectionner celui que vous imprimez) (! ne pas faire de home ou deplacer l'impression du plateau)

# 26/08/2023

- si vous avez configurer la partie alimentation de votre machine, vous pouvez programmer l'arret de l'imprimante une fois son travail terminer.
- configurer le "workorigin" pour le module cnc et laser
- auto selection du port utiliser par le demon pour chaque snapmaker

# 23/08/2023

- charger des fichiers nc et cnc dans le plugin
- ajout d'information sur les fichiers selectionner (temps de travail, si module rotatif, type machine, type d'outil)
- blocage des boutons si l'imprimante n'est pas connecter
- blocage du bouton start si le fichier choisi n'est pas compatible avec la machine (type outil, type machine, module rotatif)

# 20/08/2023

- publication du plugin