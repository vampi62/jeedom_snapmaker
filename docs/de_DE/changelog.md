# Änderungsprotokoll des Snapmaker-Plugins

>**WICHTIG**
>
>Wenn keine Informationen zum Update vorhanden sind, bedeutet dies, dass es sich ausschließlich um eine Aktualisierung der Dokumentation, der Übersetzung oder des Textes handelt.

# 08.12.2026 (Beta)

>**WICHTIG**
>
>Der Port des Daemons lässt sich nun in der Plugin-Konfiguration einstellen (ein einziger Port für alle Drucker). Das Update übernimmt automatisch den Port des ersten Druckers. Denken Sie daran, die Abhängigkeiten neu zu starten, falls Jeedom dies verlangt.

- Ein einziger Daemon für alle Drucker: Jeder Drucker verfügt über eine eigene Warteschlange; der Versand einer großen Datei blockiert weder die anderen Drucker noch die Abfrage des betreffenden Druckers
- Port und Daemon-Zyklus in der Plugin-Konfiguration (und nicht mehr pro Gerät), automatischer Neustart des Daemons bei Änderungen
- Maschinentyp wird bei der Erstellung ausgewählt (eine Schaltfläche „Hinzufügen“ pro Typ) und kann anschließend nicht mehr geändert werden
- ein Widget pro Gerätetyp (Snapmaker 2.0 / Snapmaker U1), das aus gemeinsamen Fragmenten aufgebaut ist
- Vollständige Unterstützung des Snapmaker U1: 4 Druckköpfe (Temperaturen, Sollwerte, Filament, aktiver Druckkopf), Gehäuse (Beleuchtung, Lüfter, Temperatur), Schichten, Klipper-Status
- Befehle, die in typbezogenen Definitionsdateien (core/config/machines) beschrieben sind, Temperaturen und Zeiten als numerische Befehle mit Einheit
- Der Daemon überträgt nur noch die geänderten Werte
- Korrektur: Der Callback des Daemons wurde durch die .htaccess-Datei in core/php blockiert
- Korrektur: Mehrere Snapmaker-Widgets auf derselben Seite (Datei wird an den falschen Drucker gesendet)
- Korrektur: Deaktivierung der Pause bei geöffneter Tür, Auswahlschalter für die externe Stromversorgung, Abbildung der Geräte
- Korrektur: Druckfortsetzung (doppelte Düse, Warten auf das Aufheizen vor der Fortsetzung)
- Sicherheit: Auf Dateien kann nur noch zugegriffen werden, wenn eine Verbindung zu Jeedom besteht; Dateinamen werden überprüft (relative Pfade sind nicht mehr möglich)
- Bestätigung vor dem Beenden eines Auftrags oder dem Löschen einer Datei
- Abhängigkeiten: Es wird lediglich python3-requests benötigt (wird von Jeedom verwaltet), mindestens Jeedom 4.4
- Übersetzungen: Alle Texte werden über den Jeedom-Mechanismus verarbeitet, einschließlich der Befehlsnamen und Gerätetypen in den Definitionsdateien (übersetzt anhand des Schlüssels ihrer JSON-Datei)

# 01/09/2024
- Entfernen der letzten jQuery-Befehle und Ersetzen durch JavaScript-Befehle
- Automatische Übersetzung in 6 Sprachen verfügbar (fr_FR, en_US, es_ES, de_DE, it_IT, pt_PT)

# 20/04/2024
Entfernung der meisten jQuery-Befehle und deren Ersatz durch JavaScript-Befehle

# 19/01/2024

- Generischer Typ, der auf Befehle für mobile Apps angewendet wird
- Befehle vom Typ „Aktion“, die einen Parameter erfordern, sind nun vom Typ „Nachricht“ (start, sendfile, settemp, setspeed, setzoffset) für Szenarien
    - Bei den Befehlen „start“ und „sendfile“ geben Sie den Namen der Datei an, die Sie senden möchten
    - Bei den Befehlen „settemp“, „setspeed“ und „setzoffset“ senden Sie den Wert, den Sie anwenden möchten (keine °C, mm, nur die Zahl)

# 06/01/2024

- Hinzufügen von Befehlen für das 3D-Druckmodul mit zwei Extrudern
- Hinzufügen des Befehls für die Lasergravurmodule (mit dem 1600-mW-Modul testen); das 20-W-Modul wird von der Snapmaker-API nicht richtig erkannt
- Cron-Eintrag 30 löschen
- Das Standardbild für Dateien und das Widget verursacht keine Blockierung mehr bei Dateien, die von anderen Slicern als Luban stammen

# 06/09/2023

- Benachrichtigung über den Eingang einer Bestellung
- Anzeige einer Meldung während des Hochladens einer Datei auf den Drucker

# 30/08/2023

- Schaltfläche zum Erstellen einer Wiederaufnahmedatei, falls der Druckvorgang unterbrochen wurde (wählen Sie in der Dateiliste die Datei aus, die Sie gerade drucken) (! Kehren Sie nicht zur Ausgangsposition zurück und verschieben Sie den Druck nicht vom Druckbett)

# 26/08/2023

- Wenn Sie die Stromversorgung Ihres Geräts konfiguriert haben, können Sie den Drucker so programmieren, dass er sich nach Abschluss des Druckauftrags ausschaltet.
- „Workorigin“ für das CNC- und Lasermodul konfigurieren
- Automatische Auswahl des vom Daemon für jeden Snapmaker zu verwendenden Ports

# 23/08/2023

- NC- und CNC-Dateien in das Plugin laden
- Hinzufügen von Informationen zu den ausgewählten Dateien (Bearbeitungszeit, ob Drehmodul, Maschinentyp, Werkzeugtyp)
- Tastensperre, wenn der Drucker nicht angeschlossen ist
- Sperrung der Starttaste, wenn die ausgewählte Datei nicht mit der Maschine kompatibel ist (Werkzeugtyp, Maschinentyp, Drehmodul)

# 20/08/2023

- Veröffentlichung des Plugins
