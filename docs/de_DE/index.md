# Snapmaker-Plugin

Mit dem Snapmaker-Plugin lassen sich ein oder mehrere Snapmaker-Drucker über Jeedom steuern:

- den Status des Druckers überwachen (Verbindung, laufender Druckauftrag, Fortschritt, Temperaturen, Module ...);
- Druckdateien auf Jeedom speichern, an den Drucker senden und einen Druckauftrag starten;
- Sollwerte einstellen (Temperaturen, Drehzahl, Z-Versatz ...), Achsen verfahren, G-Code senden;
- die Stromversorgung des Druckers nach Abschluss des Druckvorgangs unterbrechen (über eine Steckdose);
- Einen unterbrochenen 3D-Druck fortsetzen (Snapmaker 2.0, experimentelle Funktion).

## Unterstützte Geräte

| Typ | Modelle | Kommunikation |
| --- | --- | --- |
| **Snapmaker 2.0 (Serie A)** | A150, A250, A350 und T-Varianten, 3D-Druckmodule (1 oder 2 Düsen), Laser, CNC, Gehäuse, Drehmodul | Snapmaker-HTTP-API, Port 8080, Token auf dem Druckerbildschirm validiert |
| **Snapmaker U1 (Klipper)** | U1 (4-Kopf-Werkzeugwechsler) | Moonraker-API, Port 7125 |

Jeder Typ verfügt über eigene Befehle und ein eigenes Widget.

## Voraussetzungen und Installation

- Jeedom 4.4 oder höher.
- Nebengebäude: `python3-requests`, automatisch von Jeedom installiert (Block **Abhängigkeiten** auf der Plugin-Seite).
- Jeedom und die Drucker müssen sich im selben Netzwerk befinden. Für jeden Drucker wird eine feste IP-Adresse (reservierte DHCP-Zuweisung) empfohlen.

## Einrichtung des Plugins

Seite **Plugins → Plugin-Verwaltung → Snapmaker**:

- **Port des Daemons** (standardmäßig 12100): Lokaler TCP-Port, den Jeedom verwendet, um Befehle an den Daemon zu senden. Er muss frei sein. Unabhängig von der Anzahl der Drucker wird nur ein einziger Port verwendet.
- **Sendezyklus an Jeedom** (standardmäßig 0,5 s): Der Daemon fasst die Werte aller Drucker zusammen und überträgt sie in diesem Rhythmus an Jeedom.

Der Daemon startet automatisch neu, sobald sich einer dieser Werte ändert.

### Ein einziger Daemon für alle Drucker

Das Plugin verwendet einen einzigen Daemon (`snapmakerd`). In diesem Daemon hat jeder Drucker seine eigenen Aufträge:

- eine Aufgabe zum Herstellen einer Verbindung und zum Abfragen des Status;
- eine Warteschlange von Befehlen, die in der Reihenfolge ihres Eingangs ausgeführt werden.

Ein langwieriger Vorgang, wie beispielsweise das Senden einer großen Datei an einen Drucker, belegt nur die Warteschlange dieses Druckers. Die anderen Drucker werden weiterhin wie gewohnt abgefragt und gesteuert. Während eines Sendevorgangs wird auch die Abfrage des betreffenden Druckers fortgesetzt.

Der Daemon übermittelt an Jeedom nur die Werte, die sich geändert haben, sowie alle 5 Minuten eine vollständige Übertragung.

## Drucker hinzufügen

1. Klicken Sie auf der Plugin-Seite auf die Schaltfläche **Hinzufügen**, die dem Typ Ihres Geräts entspricht (*Snapmaker 2.0 hinzufügen* oder *Snapmaker U1 hinzufügen*).
2. Geben Sie dem Gerät einen Namen.
3. Geben Sie die Einstellungen ein und speichern Sie sie anschließend.

> **Der Gerätetyp wird bei der Erstellung ausgewählt und kann danach nicht mehr geändert werden**: Die Befehle und das Widget hängen davon ab. Für einen anderen Gerätetyp erstellen Sie bitte ein neues Gerät.

Druckereinstellungen:

- **IP-Adresse**: IP-Adresse (oder Hostname) des Druckers.
- **Token** (nur Snapmaker 2.0): Wird bei der ersten Verbindung automatisch ausgefüllt. Durch Klicken auf die Schaltfläche „Löschen“ wird es zurückgesetzt. Speichern Sie anschließend die Einstellungen und stellen Sie die Verbindung zum Drucker wieder her, um eine neue Autorisierung anzufordern.

Externe Stromversorgung (optional), wenn der Drucker an eine Steckdose angeschlossen ist:

- **Status der Steckdose**: Informationsbefehl (0 oder 1) für die Steckdose.
- **Befehl „Ein“** / **Befehl „Aus“**: Befehle zur Steuerung der Steckdose. Der Befehl „Aus“ dient auch zum automatischen Ausschalten.

Beim Duplizieren eines Geräts bleibt der Gerätetyp erhalten, nicht jedoch die Kennung.

## Erste Verbindung

### Snapmaker 2.0

1. Schalten Sie den Drucker ein und klicken Sie anschließend im Widget auf **Verbinden**.
2. Das Widget zeigt *Verbindung auf dem Druckerbildschirm bestätigen* an: Bestätigen Sie die Anfrage auf dem Touchscreen.
3. Das Token wird automatisch gespeichert. Bei nachfolgenden Verbindungen ist keine erneute Bestätigung mehr erforderlich.

Wenn der Drucker das gespeicherte Token ablehnt (beispielsweise nach einem Neustart), fordert das Plugin automatisch erneut eine Autorisierung an.

### Snapmaker U1

Die Moonraker-API des Druckers muss über Port 7125 erreichbar sein. Klicken Sie auf **Verbinden**: Es ist keine Bestätigung erforderlich.

## Das Widget

Drei Registerkarten, die über die Symbole unten rechts im Widget aufgerufen werden können:

- **Menü**: Status und Einstellungen des Druckers, in ausklappbaren Abschnitten (klicken Sie auf den Titel eines Abschnitts).
- **Dateien**: Auf Jeedom gespeicherte Dateien.
- **Achsen**: Manuelle Bewegung und G-Code-Konsole. Dieses Bedienfeld ist verfügbar, wenn der Drucker angeschlossen ist und sich im Ruhezustand befindet (beim Modell U1 auch im Pausenmodus).

Das Symbol oben rechts im Widget aktualisiert die Dateiliste.

### Abschnitt „Drucker“ (allgemein)

- Ein- und Ausschalten sowie automatische Wiederzuschaltung.
- Druckerstatus.
- Während eines Auftrags: Pause, Fortsetzen, Stopp (mit Bestätigung), aktuelle Datei, Fortschritt, verstrichene und verbleibende Zeit.
- Anweisungen zu Geschwindigkeit und Z-Versatz. Stellen Sie den Wert mit **-** / **+** ein (oder geben Sie ihn ein) und bestätigen Sie anschließend mit der grünen Taste.

### Snapmaker 2.0

- **Module**: montiertes Gerät, Gehäuse, Drehmodul, Not-Aus-Schalter, Luftreiniger.
- **Werkzeug**: Anzeige entsprechend dem montierten Werkzeug.
  - 3D-Druck: Temperaturen und Sollwerte für die Druckplatte und die Düse (oder die beiden Düsen), Filament, Be- und Entladen.
  - Laser: Kamera, Leistung, Brennweite, Fehler.
- **Gehäuse** (falls vorhanden): Beleuchtung, Belüftung, Pause bei geöffneter Tür, Türstatus.
- **Achsen**: X, Y, Z, Extruder, B-Achse, falls ein Drehmodul vorhanden ist. Für Laser und CNC: Leistungseinstellung (10 bis 50 %), Festlegung des Arbeitsursprungs und Rückkehr zu diesem Ursprung.

### Snapmaker U1

- **Druckköpfe**: Für jeden der 4 Druckköpfe (T0 bis T3) werden Temperatur und Sollwert, Typ und Farbe des Filaments sowie eine Warnmeldung angezeigt, wenn kein Filament erkannt wird. Über eine Schaltfläche wird der Druckkopf aktiviert; der aktivierte Druckkopf ist eingerahmt.
- Druckbett: Temperatur und Sollwert. Einlegen/Entnehmen des Filaments (Makros `LOAD_FILAMENT` / `UNLOAD_FILAMENT` (der Firmware).
- **Gehäuse**: Temperatur, Beleuchtung, Drehzahl des Raumventilators und des Gehäuseventilators.
- Aktuelle Schicht / Anzahl der Schichten während eines Auftrags.
- Ein rotes Banner weist auf einen abnormalen Zustand von Klipper hin (Notabschaltung, Fehler ...).

### Stromversorgung (gemeinsam)

Wenn eine vernetzte Steckdose konfiguriert ist: Status der Steckdose, Schaltflächen **Einschalten** / **Ausschalten**. Das Ausschalten wird während eines laufenden Vorgangs nicht zugelassen.

## Dateien

- **Datei hinzufügen**: Hochladen einer Datei auf Jeedom (maximal 500 MB). Unterstützte Formate: `.gcode`, `.nc`, `.cnc` (Snapmaker 2.0) und `.gcode` (U1).
- Wählen Sie eine Datei aus der Liste aus, um deren Informationen anzuzeigen, die aus dem Dateikopf ausgelesen werden: geschätzte Dauer, Anzahl der Zeilen, Typ, Werkzeug, Drehachse.
- **Starten**: Sendet die Datei an den Drucker und startet den Druckauftrag. Diese Schaltfläche ist nur aktiv, wenn der Drucker angeschlossen ist, sich im Ruhezustand befindet und die Datei mit dem montierten Werkzeug (Snapmaker 2.0) übereinstimmt.
- **An den Drucker senden**: Kopiert die Datei auf den Drucker, ohne den Druckauftrag zu starten.
- **Herunterladen** / **Löschen**.

Die Dateien werden im Verzeichnis gespeichert `data/` des Plugins. Sie sind nur für Benutzer zugänglich, die bei Jeedom angemeldet sind.

### Fortsetzen eines unterbrochenen Druckvorgangs (Snapmaker 2.0, experimentell)

Nach einer Unterbrechung (z. B. durch einen Stromausfall) während eines 3D-Druckvorgangs:

1. Berühren Sie die Achsen des Druckers nicht, damit die Ausrichtung nicht verschoben wird.
2. Die Druckdatei muss immer in der Liste aufgeführt sein, und der Drucker muss von Jeedom **getrennt** sein.
3. Wählen Sie diese Datei aus und klicken Sie dann auf **Übernehmen**.
4. Das Plugin erstellt die Datei `reprise_<nom du fichier>`. Dieser stellt die Temperaturen (bis die Heizung hochgefahren ist), die Extrusion und die Höhe der unterbrochenen Schicht wieder her und setzt den Druck an der Stelle fort, an der er unterbrochen wurde.
5. Schließen Sie den Drucker an und starten Sie die Datei `reprise_...`. Beobachten Sie den Beginn der Erholung.

## Automatische Wiederzuschaltung und automatische Abschaltung

- **Automatische Wiederverbindung**: Wenn diese Funktion aktiviert ist, versucht Jeedom jede Minute, die Verbindung wiederherzustellen, solange der Drucker nicht verbunden ist (Drucker aus- und wieder eingeschaltet, Netzwerkunterbrechung ...).
- **Automatische Abschaltung** (Abschnitt „Stromversorgung“, während eines Auftrags): Nach Abschluss des Auftrags trennt Jeedom den Drucker vom Netz und schaltet ihn anschließend mit dem Befehl „off“ an der Steckdose aus. Die Option deaktiviert sich danach automatisch.

## Steuerungen

Befehle vom Subtyp *message* erwarten einen Wert im Feld „message“. Für Szenarien gilt:

- `start` und `sendfile` : Dateiname (wie er in der Liste angezeigt wird);
- Hinweise: Nur der Wert, ohne Einheit (`210`, `0.05`...).

Bestimmte Aktionen werden je nach Status des Druckers abgelehnt, der in der Spalte *Zustand* angegeben ist (`IDLE` im Ruhezustand, `RUNNING` in Arbeit, `PAUSED` (in Pause). Eine Ablehnung wird durch den Code 5 in `returnstatus`.

Befehle, die mit einer älteren Version erstellt wurden, behalten ihren Namen; die unten aufgeführten Namen beziehen sich auf die neuen Geräte.

### Allgemeine Befehle

| Info | Name | Wert |
| --- | --- | --- |
| `statusconnect` | Verbindungsstatus | 0 nicht verbunden, 1 verbunden, 2 wartet auf Bestätigung |
| `printStatus` | Druckstatus | `IDLE`, `RUNNING`, `PAUSED`... |
| `autoconnect` | Automatische Wiederverbindung | 0 / 1 |
| `autoshutdown` | Automatische Abschaltung | 0 / 1 |
| `returnstatus` | Rücksendung | `<commande> : <code>`, siehe unten |
| `filelist` | Dateiliste | JSON |
| `fileName` | Aktuelle Datei | Text |
| `progress` | Fortschritt | Digitalisierung, von 0 auf 1 |
| `elapsedTime` | Verstrichene Zeit | digital (s) |
| `remainingTime` | Verbleibende Zeit | digital (s) |
| `estimatedTime` | Geschätzte Dauer | digital (s) |
| `heatedBedTemperature` | Temperatur der Kochplatte | digital (°C) |
| `heatedBedTargetTemperature` | Sollwert | digital (°C) |
| `offsetZ` | Z-Versatz | digital (mm) |
| `homed` | Hergestellt von | `true` / `false` |
| `led` | Beleuchtung | 0 bis 100 |

| Aktion | Name | Untertyp | Bedingung |
| --- | --- | --- | --- |
| `refresh` | Aktualisieren (Dateiliste) | Sonstiges | |
| `connect` / `disconnect` | Verbinden / Trennen | Sonstiges | |
| `setautoconnect` / `unsetautoconnect` | Automatische Wiederverbindung aktivieren/deaktivieren | Sonstiges | |
| `setautoshutdown` / `unsetautoshutdown` | Automatische Abschaltung aktivieren/deaktivieren | Sonstiges | |
| `start` | Datei starten | Meldung | wenn IDLE |
| `sendfile` | Datei senden | Nachricht | wenn IDLE |
| `pause` | Pause | Sonstiges | wenn RUNNING |
| `resume` | Fortsetzen | Sonstiges | wenn PAUSED |
| `stop` | Beenden | Sonstiges | außer IDLE |
| `reload` / `unload` | Filament einlegen / entnehmen | Sonstiges | außer RUNNING |
| `settempbed` | Sollwert für die Platte einstellen | Meldung | |
| `setzoffset` | Z-Versatz einstellen | Meldung | |
| `setlight` / `unsetlight` | Licht ein-/ausschalten | Sonstiges | |

### Snapmaker 2.0

| Info | Name | Wert |
| --- | --- | --- |
| `headType` | Kopfart | 1 3D-Druck, 2 CNC, 3/4/6/7 Laser, 5 3D-Druck mit 2 Düsen |
| `toolHead` | Tool | Text |
| `hasEnclosure` | Lautsprecherbox vorhanden | `true` / `false` |
| `nozzleTemperature` / `nozzleTargetTemperature` | Temperatur / Sollwert Düse | digital (°C) |
| `nozzleTemperature1` / `nozzleTargetTemperature1` | Temperatur / Sollwert Düse 1 | digital (°C) |
| `nozzleTemperature2` / `nozzleTargetTemperature2` | Temperatur / Sollwert Düse 2 | digital (°C) |
| `isFilamentOut` | Kein Filament | `true` / `false` |
| `saveworkSpeed` | Betriebsgeschwindigkeit | digital (%), zuletzt gesendeter Sollwert |
| `totalLines` / `currentLine` | Anzahl der Zeilen / aktuelle Zeile | numerisch |
| `laserCamera`, `laserPower`, `laserFocalLength`, `laser10WErrorState` | Lasermodul | Text |
| `enclosure`, `rotaryModule`, `emergencyStopButton`, `airPurifier` | Vorhandene Module | `true` / `false` |
| `isEnclosureDoorOpen`, `doorSwitchCount`, `stopIfEnclosureDoorOpen`, `isReady`, `isDoorEnabled` | Box | Text |
| `fan` | Kastenlüftung | 0 / 1 |

| Aktion | Name | Untertyp | Bedingung |
| --- | --- | --- | --- |
| `execcomande` | G-Code-Befehl senden | Meldung | wenn IDLE |
| `settempnozzle` | Düsen-Sollwert einstellen | Meldung | |
| `settempnozzle1` / `settempnozzle2` | Sollwert für Düse 1 / 2 einstellen | Meldung | |
| `setspeed` | Arbeitsgeschwindigkeit einstellen | Meldung | |
| `setfan` / `unsetfan` | Lüftung ein-/ausschalten | Sonstiges | |
| `setpauseifopen` / `unsetpauseifopen` | Pause bei geöffneter Tür aktivieren/deaktivieren | Sonstiges | |

### Snapmaker U1

| Info | Name | Wert |
| --- | --- | --- |
| `klipperState` | Klipper-Druckstatus | `standby`, `printing`, `paused`, `complete`, `cancelled`, `error` |
| `klippyState` | Klipper-Status | `ready`, `startup`, `shutdown`, `error` |
| `currentLayer` / `totalLayers` | Aktuelle Schicht / Anzahl der Schichten | digital |
| `activeExtruder` | Aktiver Kopf | digital, 1 bis 4 (1 = T0) |
| `nozzleTemperature1` bis `4` | Düsentemperatur 1 bis 4 | digital (°C) |
| `nozzleTargetTemperature1` bis `4` | Sollwert Düse 1 bis 4 | digital (°C) |
| `filamentType1` bis `4` | Filament für Druckkopf 1 bis 4 | Text (PLA, PETG...) |
| `filamentColor1` bis `4` | Farbe des Druckkopf-Filaments 1 bis 4 | `#RRGGBB` |
| `filamentDetected1` bis `4` | Filament an Kopf 1 bis 4 erkannt | `true` / `false` |
| `chamberTemperature` | Gehäusetemperatur | digital (°C) |
| `speedFactor` | Drehzahl | digital (%) |
| `fanSpeed` | Raumventilator | digital (%) |
| `chamberFanSpeed` | Kastenventilator | digital (%) |

| Aktion | Name | Untertyp | Bedingung |
| --- | --- | --- | --- |
| `execcomande` | G-Code-Befehl senden | Meldung | außer RUNNING |
| `settempnozzle1` bis `4` | Sollwert für Düse 1 bis 4 einstellen | Meldung | |
| `selecttool` | Kopf auswählen (1 bis 4) | Meldung | außer RUNNING |
| `setspeed` | Drehzahl einstellen (%) | Meldung | |
| `setfanspeed` | Raumventilator einstellen (0 bis 100 %) | Meldung | |
| `setchamberfan` | Gehäuselüfter einstellen (0 bis 100 %) | Meldung | |

### Rückgabecodes (`returnstatus`)

Die Steuerung `returnstatus` nimmt den Wert an `<commande> : <code>` nach jeder Aktion. Das Widget zeigt eine entsprechende Benachrichtigung an.

| Code | Bedeutung |
| --- | --- |
| 200 bis 299 | Erfolg (vom Drucker zurückgegebener HTTP-Code) |
| 1 | Datei auf Jeedom nicht gefunden |
| 2 | Nicht unterstütztes Dateiformat oder Versand abgelehnt |
| 3 | Befehl wird von diesem Druckertyp nicht erkannt |
| 4 | Drucker nicht verbunden |
| 5 | Befehl von Jeedom aufgrund des aktuellen Druckerstatus abgelehnt |
| 6 | Kommunikationsfehler mit dem Drucker |
| Sonstiges | Vom Drucker zurückgegebenen Fehler (HTTP-Code) |

## Informationen

- Die Kalibrierung und das Firmware-Update sind im Plugin nicht verfügbar: Führen Sie diese Vorgänge über den Bildschirm des Druckers durch.
- Der Laser und die CNC-Steuerung können über das Achsen-Bedienfeld mit bis zu 50 % ihrer Leistung aktiviert werden. Den Laser sollten Sie nur in unmittelbarer Nähe der Maschine, nur für kurze Zeit und mit den entsprechenden Schutzvorrichtungen aktivieren.
- Snapmaker 2.0: Ein Druckvorgang wird nicht gestartet, wenn der Filamentsensor kein Filament erkennt. Bei Problemen mit dem Sensor muss der G-Code-Befehl `M412 S0` deaktiviert es und `M412 S1` aktiviert es. Wenn es deaktiviert ist, stellen Sie ausreichend Filament bereit.
- Das Plugin wurde auf einem Snapmaker 2.0 A350T mit den Modulen 3D-Druck, 1,6-W- und 20-W-Laser, CNC und Gehäuse getestet. Ähnliche Modelle sollten ebenfalls funktionieren.

## Fehlerbehebung

- **Der Daemon startet nicht**: Überprüfen Sie das Protokoll `snapmakerd`.
  - *Probleme bei der Netzwerkkommunikation*: Der Daemon kann keine Verbindung zu Jeedom herstellen; überprüfen Sie die Netzwerkkonfiguration von Jeedom (interner Zugriff).
  - Socket-Fehler: Der Port des Daemons wird bereits verwendet; wählen Sie in der Plugin-Konfiguration einen anderen Port aus.
- **Der Drucker lässt sich nicht verbinden**: Überprüfen Sie die IP-Adresse und stellen Sie sicher, dass der Drucker eingeschaltet und über Jeedom erreichbar ist (Port 8080 für den Snapmaker 2.0, 7125 für den U1). Die Protokolle `snapmaker` (Jeedom) und `snapmakerd` (Daemon) protokolliert jeden Versuch; versetzen Sie das Plugin in den *Debug*-Modus, um weitere Details zu erhalten.
- **Snapmaker 2.0: Die Bestätigung wird nicht auf dem Bildschirm angezeigt**: Setzen Sie das Token im Gerät zurück, speichern Sie die Einstellungen und stellen Sie die Verbindung erneut her.

Bei Fragen oder Anregungen eröffnen Sie bitte ein Issue auf dem GitHub-Repository des Plugins: https://github.com/vampi62/jeedom_snapmaker oder besuchen Sie das Jeedom-Community-Forum: https://community.jeedom.com/

## Für Entwickler

### Code-Organisation

| Element | Funktion |
| --- | --- |
| `core/config/machines/common.json` | Gemeinsame Bedienelemente für alle Typen |
| `core/config/machines/<type>.json` | Definition eines Typs: Bezeichnung, Bild, Widget, Dateiendungen, Befehle |
| `core/class/snapmaker.class.php` | Ausstattung: Erstellung von Befehlen, Daemon, Callback, Dateien, Widget |
| `core/php/snapmaker.inc.php` | Daemon-Callback (durch den API-Schlüssel geschützt) |
| `core/ajax/snapmaker.ajax.php` | Dateien: Senden, Löschen, Herunterladen, Wiederherstellen |
| `core/template/dashboard/<type>.html` | Widget für einen Maschinentyp |
| `core/template/dashboard/parts/*.html` | Gemeinsame Komponenten der Widgets: JS/CSS-Basis, Anmeldung, laufende Aufgaben, Stromversorgung, Dateien, Achsen, Navigationsleiste |
| `resources/snapmakerd/snapmakerd.py` | Daemon: ein einziger Socket, Verteilung der Nachrichten auf die einzelnen Drucker |
| `resources/snapmakerd/machines/<type>.py` | Kommunikation mit einem Maschinentyp |

### Definition der Befehle (`core/config/machines/*.json`)

Jeder Befehl wird beschrieben durch `logicalId`, `name` (geschrieben `{{Nom}}`, siehe *Übersetzungen*), `type` (`info` / `action`) und `subType`. Optionale Schlüssel:

- `unit` ; `visible` (`false` (um das Steuerelement bei der Erstellung auszublenden); `repeatEvent` (identische Ereignisse wiederholen);
- `daemon` : Befehl an den Daemon übermittelt (Methode `cmd_<daemon>` der Python-Klasse);
- `params` : Feste Parameter, die an den Daemon übergeben werden (z. B. `{"tool": 2}`) ; `value` : fester Wert (ansonsten die Meldung, der Schieberegler oder das Auswahlfeld des Befehls);
- `requireStatus` / `forbidStatus` : Statusmeldungen (`printStatus`), für die die Aktion zugelassen bzw. abgelehnt wird;
- `file` : Der Wert ist ein Dateiname aus dem Verzeichnis `data/` des Druckers;
- `storeInfo` : Der gesendete Wert wird ebenfalls in diesem Info-Befehl gespeichert;
- `local` : Aktion, die von Jeedom ohne den Daemon verarbeitet wird (`refreshFiles`oder `setInfo` mit `info` und `value`).

Fehlende Befehle werden bei jedem Speichern der Geräte angelegt. Typ und Untertyp der vorhandenen Befehle werden aktualisiert.

### Gerätetyp hinzufügen

1. Erstellen `core/config/machines/<type>.json` (Bezeichnung, Bild, `widget`, `fileExtensions`, Steuerung).
2. Widget erstellen `core/template/dashboard/<widget>.html` durch Zusammensetzen der gemeinsamen Fragmente (`#part:core#`, `#part:connection#`, `#part:job#`, `#part:power#`, `#part:files#`, `#part:axes#`, `#part:footer#` (zuletzt).
3. Erstellen `resources/snapmakerd/machines/<type>.py` : eine Klasse, die von `Machine` mit `TYPE`, `DEFAULT_PORT`, `open_session()`, `poll()` (Wörterbuch) `{logicalId: valeur}`) und die Methoden `cmd_<commande>(value, params)`. Melden Sie es unter `machines/__init__.py`.

### Übersetzungen

Das Plugin nutzt den Übersetzungsmechanismus von Jeedom: Kein angezeigter Text ist fest codiert.

- PHP: `__('Texte', __FILE__)` ;
- Seiten, Desktop-JS und Widget-Vorlagen: `{{Texte}}` ;
- Vom JavaScript eines Widgets verwendete Texte: in einem ausgeblendeten Element platziert (`<span data-sm-text="clé">{{Texte}}</span>` in `parts/core.html`) und gelesen mit `sm.text('clé')` : Eine Übersetzung, die ein Apostroph enthält, darf das JavaScript nicht beeinträchtigen;
- Definitionsdateien `core/config/machines/*.json` : `label`, `description` und `name` sind geschrieben `{{Texte}}` und mit dem Schlüssel aus ihrer JSON-Datei übersetzt.

Jede Vorlage und jedes Widget-Fragment wird mit einem eigenen Pfad übersetzt (`loadWidgetTemplate()`). Die Dateien `core/i18n/*.json` werden durch den GitHub-Übersetzungs-Workflow generiert (Push auf den Branch `beta`) anhand dieser Texte: Es muss nichts von Hand eingetragen werden.

### Protokoll zwischen Jeedom und dem Daemon

- Jeedom an Daemon (eine JSON-Zeile pro Verbindung über den lokalen Socket):
  - `{"apikey", "cmd": "printer_add", "id", "config": {"type", "name", "host", "token", "autoconnect"}}` : Hinzufügen oder Aktualisieren eines Druckers;
  - `{"apikey", "cmd": "printer_remove", "id"}` : Entfernen eines Druckers;
  - `{"apikey", "cmd": "<commande>", "id", "value", "params", "config"}` : Befehl für einen Drucker (`connect` und `disconnect` (inklusive).
- Daemon für Jeedom (HTTP-Callback):
  - `{"daemonStarted": "1"}` beim Start: Jeedom gibt dann die Liste der aktiven Drucker zurück;
  - `{"devices": {"<id>": {"<logicalId>": valeur}}}` : Werte der Befehle „info“ oder `token` (Mit dem Snapmaker 2.0 hergestelltes Teil).
