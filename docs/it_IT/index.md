# Plugin Snapmaker

Il plugin Snapmaker consente di controllare una o più stampanti Snapmaker da Jeedom:

- monitorare lo stato della stampante (connessione, lavoro in corso, avanzamento, temperature, moduli...);
- salvare i file di stampa su Jeedom, inviarli alla stampante e avviare un processo di stampa;
- impostare i parametri (temperature, velocità, offset Z...), spostare gli assi, inviare codice G;
- interrompere l'alimentazione della stampante al termine del lavoro (tramite una presa collegata);
- riprendere una stampa 3D interrotta (Snapmaker 2.0, funzionalità sperimentale).

## Dispositivi supportati

| Tipo | Modelli | Comunicazione |
| --- | --- | --- |
| **Snapmaker 2.0 (serie A)** | A150, A250, A350 e varianti T, moduli di stampa 3D (1 o 2 ugelli), laser, CNC, telaio, modulo rotante | API HTTP Snapmaker, porta 8080, token convalidato sul display della stampante |
| **Snapmaker U1 (Klipper)** | U1 (cambiautensili a 4 teste) | API Moonraker, porta 7125 |

Ogni tipo ha i propri comandi e il proprio widget.

## Requisiti e installazione

- Jeedom 4.4 o versioni successive.
- Dipendenza: `python3-requests`, installata automaticamente da Jeedom (sezione **Dipendenze** della pagina del plugin).
- Jeedom e le stampanti devono trovarsi sulla stessa rete. Si consiglia di assegnare un indirizzo IP fisso (allocazione DHCP riservata) a ciascuna stampante.

## Configurazione del plugin

Pagina **Plugin → Gestione plugin → Snapmaker**:

- **Porta del demone** (12100 per impostazione predefinita): porta TCP locale utilizzata da Jeedom per inviare i comandi al demone. Deve essere libera. Viene utilizzata una sola porta, indipendentemente dal numero di stampanti.
- **Ciclo di invio a Jeedom** (0,5 s per impostazione predefinita): il demone raggruppa i valori di tutte le stampanti e li trasmette a Jeedom con questa frequenza.

Il demone si riavvia automaticamente quando uno di questi valori cambia.

### Un unico servizio per tutte le stampanti

Il plugin utilizza un unico demone (`snapmakerd`). In questo servizio, ogni stampante ha i propri processi:

- un'operazione di connessione e di interrogazione dello stato;
- una coda di comandi, eseguiti nell'ordine di arrivo.

Un'operazione di lunga durata, come l'invio di un file di grandi dimensioni a una stampante, occupa solo la coda di quella stampante. Le altre stampanti continuano a essere interrogate e gestite normalmente. Durante l'invio, anche l'interrogazione della stampante interessata prosegue.

Il demone trasmette a Jeedom solo i valori che sono cambiati, oltre a un invio completo ogni 5 minuti.

## Aggiungi una stampante

1. Nella pagina del plugin, clicca sulla scheda **Aggiungi** corrispondente al tipo della tua macchina (*Aggiungi Snapmaker 2.0* o *Aggiungi Snapmaker U1*).
2. Assegnare un nome all'apparecchio.
3. Inserisci i parametri e salva.

> **Il tipo di macchina viene selezionato al momento della creazione e non può più essere modificato**: i comandi e il widget dipendono da esso. Per un altro tipo di macchina, creare un nuovo dispositivo.

Impostazioni della stampante:

- **Indirizzo IP**: indirizzo IP (o nome host) della stampante.
- **Token** (solo Snapmaker 2.0): viene compilato automaticamente al primo collegamento. Il pulsante "Cancella" lo azzera. Salvare quindi e ricollegare la stampante per richiedere una nuova autorizzazione.

Alimentazione esterna (opzionale), se la stampante è collegata a una presa di corrente:

- **Stato della presa**: comando informativo (0 o 1) della presa.
- **Comando "on"** / **Comando "off"**: comandi che attivano l'azione della presa. Il comando "off" serve anche per lo spegnimento automatico.

La duplicazione di un'apparecchiatura mantiene il tipo di macchina ma non il token.

## Prima connessione

### Snapmaker 2.0

1. Accendi la stampante, quindi fai clic su **Connetti** nel widget.
2. Il widget visualizza *Confermare la connessione sullo schermo della stampante*: accettare la richiesta sul touchscreen.
3. Il token viene registrato automaticamente. Le connessioni successive non richiedono più alcuna conferma.

Se la stampante rifiuta il token registrato (ad esempio dopo un ripristino), il plugin richiede automaticamente una nuova autorizzazione.

### Snapmaker U1

L'API Moonraker della stampante deve essere raggiungibile sulla porta 7125. Fare clic su **Connetti**: non è necessaria alcuna conferma.

## Il widget

Tre pannelli, accessibili tramite le icone in basso a destra del widget:

- **Menu**: stato e impostazioni della stampante, suddivisi in sezioni a tendina (fare clic sul titolo di una sezione).
- **File**: file memorizzati su Jeedom.
- **Assi**: spostamenti manuali e console G-code. Questo pannello è disponibile quando la stampante è collegata e inattiva (anche in pausa per la U1).

L'icona in alto a destra del widget aggiorna l'elenco dei file.

### Sezione Stampante (comune)

- Connessione / disconnessione e riconnnessione automatica.
- Stato della stampante.
- Durante un'operazione: pausa, ripresa, arresto (con conferma), file in corso, avanzamento, tempo trascorso e rimanente.
- Impostazioni di velocità e offset Z. Impostare il valore con **-** / **+** (o digitarlo), quindi confermare con il pulsante verde.

### Snapmaker 2.0

- **Moduli**: strumento montato, cassonetto, modulo rotante, pulsante di arresto di emergenza, purificatore d'aria.
- **Utensile**: visualizzazione adattata all'utensile montato.
  - Stampa 3D: temperature e impostazioni del piano di stampa e dell'ugello (o dei 2 ugelli), filamento, caricamento/scaricamento.
  - Laser: telecamera, potenza, lunghezza focale, errori.
- **Cassonetto** (se presente): illuminazione, ventilazione, sospensione del funzionamento se la porta è aperta, stato della porta.
- **Assi**: X, Y, Z, estrusore/i, asse B se è presente il modulo rotante. Per il laser e il CNC: regolazione della potenza (dal 10 al 50%), definizione dell'origine di lavoro e ritorno a tale origine.

### Snapmaker U1

- **Testine**: per ciascuna delle 4 testine (da T0 a T3), temperatura e valore di setpoint, tipo e colore del filamento, avviso se non viene rilevato alcun filamento. Un pulsante attiva la testina; la testina attiva è evidenziata.
- Vassoio: temperatura e valore di riferimento. Caricamento/scaricamento del filamento (macro `LOAD_FILAMENT` / `UNLOAD_FILAMENT` del firmware).
- **Unità centrale**: temperatura, illuminazione, velocità del ventilatore della stanza e del ventilatore dell'unità centrale.
- Fase in corso / numero di fasi durante un processo.
- Una barra rossa segnala una condizione anomala di Klipper (arresto di emergenza, errore...).

### Alimentazione (comune)

Se è configurata una presa intelligente: stato della presa, pulsanti **Accendi** / **Spegni**. Lo spegnimento non è consentito durante un'operazione in corso.

## File

- **Aggiungi un file**: invio di un file su Jeedom (massimo 500 MB). Formati accettati: `.gcode`, `.nc`, `.cnc` (Snapmaker 2.0) e `.gcode` (U1).
- Selezionare un file dall'elenco per visualizzarne le informazioni, ricavate dall'intestazione del file: durata stimata, numero di righe, tipo, strumento, asse rotante.
- **Avvia**: invia il file alla stampante e avvia il processo di stampa. Questo pulsante è attivo solo se la stampante è collegata, in standby e se il file corrisponde allo strumento montato (Snapmaker 2.0).
- **Invia alla stampante**: copia il file sulla stampante senza avviare il processo di stampa.
- **Scarica** / **Elimina**.

I file sono memorizzati nella directory `data/` del plugin. Sono accessibili solo agli utenti connessi a Jeedom.

### Ripresa di una stampa interrotta (Snapmaker 2.0, in fase sperimentale)

In caso di interruzione (ad esempio di corrente) durante una stampa 3D:

1. Non toccare gli assi della stampante, per evitare di spostare il punto di ripresa.
2. Il file da stampare deve sempre essere presente nell'elenco e la stampante deve essere **disconnessa** da Jeedom.
3. Selezionare questo file, quindi fare clic su **Riprendi**.
4. Il plugin crea il file `reprise_<nom du fichier>`. Questo ripristina le temperature (in attesa del riscaldamento), l'estrusione e lo spessore dello strato interrotto, quindi riprende dalla riga in cui la stampa si era interrotta.
5. Collegare la stampante e avviare il file `reprise_...`. Tenete d'occhio l'inizio della ripresa.

## Riconnessione automatica e spegnimento automatico

- **Riconnessione automatica**: se attivata, Jeedom riavvia la connessione ogni minuto finché la stampante rimane disconnessa (stampante spenta e poi riaccesa, interruzione della rete...).
- **Spegnimento automatico** (sezione Alimentazione, durante un lavoro): al termine del lavoro, Jeedom disconnette la stampante e poi la spegne tramite il comando "off" della presa. L'opzione si disattiva quindi automaticamente.

## Comandi

I comandi di azione del sottotipo *message* richiedono un valore nel campo message. Per gli scenari:

- `start` e `sendfile` : nome del file (come appare nell'elenco);
- istruzioni: solo il valore, senza unità di misura (`210`, `0.05`...).

Alcune azioni vengono rifiutate a seconda dello stato della stampante, indicato nella colonna *Condizione* (`IDLE` a riposo, `RUNNING` al lavoro, `PAUSED` (in pausa). Un rifiuto viene segnalato dal codice 5 in `returnstatus`.

I comandi creati con una versione precedente mantengono il loro nome; i nomi riportati di seguito sono quelli dei nuovi dispositivi.

### Comandi comuni

| Informazioni | Nome | Valore |
| --- | --- | --- |
| `statusconnect` | Stato connessione | 0 disconnessa, 1 connessa, 2 in attesa di conferma |
| `printStatus` | Stato di stampa | `IDLE`, `RUNNING`, `PAUSED`... |
| `autoconnect` | Riconnessione automatica | 0 / 1 |
| `autoshutdown` | Spegnimento automatico | 0 / 1 |
| `returnstatus` | Reso | `<commande> : <code>`, vedi sotto |
| `filelist` | Elenco dei file | JSON |
| `fileName` | File corrente | testo |
| `progress` | Progressi | digitale, da 0 a 1 |
| `elapsedTime` | Tempo trascorso | digitale (s) |
| `remainingTime` | Tempo rimanente | digitale (s) |
| `estimatedTime` | Tempo stimato | digitale (s) |
| `heatedBedTemperature` | Temperatura del piano | digitale (°C) |
| `heatedBedTargetTemperature` | Impostazione temperatura | digitale (°C) |
| `offsetZ` | Offset Z | digitale (mm) |
| `homed` | Realizzato da | `true` / `false` |
| `led` | Illuminazione | Da 0 a 100 |

| Azione | Nome | Sottotipo | Condizione |
| --- | --- | --- | --- |
| `refresh` | Aggiorna (elenco dei file) | altro | |
| `connect` / `disconnect` | Connetti / Disconnetti | altro | |
| `setautoconnect` / `unsetautoconnect` | Attiva/disattiva la riconnessione automatica | altro | |
| `setautoshutdown` / `unsetautoshutdown` | Attiva/disattiva lo spegnimento automatico | altro | |
| `start` | Avvia un file | messaggio | se IDLE |
| `sendfile` | Invia un file | messaggio | se IDLE |
| `pause` | Pausa | altro | se RUNNING |
| `resume` | Riprendi | altro | se PAUSED |
| `stop` | Interrompi | altro | tranne IDLE |
| `reload` / `unload` | Caricare/scaricare il filamento | altro | tranne RUNNING |
| `settempbed` | Impostare il valore di riferimento del plateau | messaggio | |
| `setzoffset` | Regolare l'offset Z | messaggio | |
| `setlight` / `unsetlight` | Accendere/spegnere la luce | altro | |

### Snapmaker 2.0

| Informazioni | Nome | Valore |
| --- | --- | --- |
| `headType` | Tipo di testina | 1 stampa 3D, 2 CNC, 3/4/6/7 laser, 5 stampa 3D a 2 ugelli |
| `toolHead` | Strumento | testo |
| `hasEnclosure` | Presenza del mobile | `true` / `false` |
| `nozzleTemperature` / `nozzleTargetTemperature` | Temperatura / valore di riferimento ugello | digitale (°C) |
| `nozzleTemperature1` / `nozzleTargetTemperature1` | Temperatura / valore di riferimento ugello 1 | digitale (°C) |
| `nozzleTemperature2` / `nozzleTargetTemperature2` | Temperatura / valore di riferimento ugello 2 | digitale (°C) |
| `isFilamentOut` | Filamento mancante | `true` / `false` |
| `saveworkSpeed` | Velocità di funzionamento | digitale (%), ultimo valore di riferimento inviato |
| `totalLines` / `currentLine` | Numero di linee / linea attiva | digitale |
| `laserCamera`, `laserPower`, `laserFocalLength`, `laser10WErrorState` | Modulo laser | testo |
| `enclosure`, `rotaryModule`, `emergencyStopButton`, `airPurifier` | Moduli disponibili | `true` / `false` |
| `isEnclosureDoorOpen`, `doorSwitchCount`, `stopIfEnclosureDoorOpen`, `isReady`, `isDoorEnabled` | Box | testo |
| `fan` | Ventilazione a cassetta | 0 / 1 |

| Azione | Nome | Sottotipo | Condizione |
| --- | --- | --- | --- |
| `execcomande` | Invia un comando G-code | messaggio | se IDLE |
| `settempnozzle` | Impostare il valore di riferimento dell'ugello | messaggio | |
| `settempnozzle1` / `settempnozzle2` | Impostare il valore di riferimento per l'ugello 1 / 2 | messaggio | |
| `setspeed` | Regolare la velocità di lavoro | messaggio | |
| `setfan` / `unsetfan` | Accendere/spegnere la ventilazione | altro | |
| `setpauseifopen` / `unsetpauseifopen` | Attiva/disattiva la pausa "porta aperta" | altro | |

### Snapmaker U1

| Informazioni | Nome | Valore |
| --- | --- | --- |
| `klipperState` | Stato di stampa Klipper | `standby`, `printing`, `paused`, `complete`, `cancelled`, `error` |
| `klippyState` | Stato Klipper | `ready`, `startup`, `shutdown`, `error` |
| `currentLayer` / `totalLayers` | Livello corrente / numero di livelli | digitale |
| `activeExtruder` | Testa attiva | digitale, da 1 a 4 (1 = T0) |
| `nozzleTemperature1` a `4` | Temperatura ugelli da 1 a 4 | digitale (°C) |
| `nozzleTargetTemperature1` a `4` | Impostazione ugelli da 1 a 4 | digitale (°C) |
| `filamentType1` a `4` | Filamento testa da 1 a 4 | testo (PLA, PETG...) |
| `filamentColor1` a `4` | Colore del filamento delle testine da 1 a 4 | `#RRGGBB` |
| `filamentDetected1` a `4` | Filamento rilevato nelle testine da 1 a 4 | `true` / `false` |
| `chamberTemperature` | Temperatura del vano | digitale (°C) |
| `speedFactor` | Velocità | digitale (%) |
| `fanSpeed` | Ventilatore per ambienti | digitale (%) |
| `chamberFanSpeed` | Ventilatore da incasso | digitale (%) |

| Azione | Nome | Sottotipo | Condizione |
| --- | --- | --- | --- |
| `execcomande` | Invia un comando G-code | messaggio | tranne RUNNING |
| `settempnozzle1` a `4` | Impostare il valore di riferimento per gli ugelli da 1 a 4 | messaggio | |
| `selecttool` | Selezionare la testa (da 1 a 4) | messaggio | tranne RUNNING |
| `setspeed` | Regolare la velocità (%) | messaggio | |
| `setfanspeed` | Regolare il ventilatore della stanza (da 0 a 100 %) | messaggio | |
| `setchamberfan` | Regolare il ventilatore del cassonetto (da 0 a 100 %) | messaggio | |

### Codici di restituzione (`returnstatus`)

Il comando `returnstatus` assume il valore `<commande> : <code>` dopo ogni azione. Il widget visualizza una notifica corrispondente.

| Codice | Significato |
| --- | --- |
| Da 200 a 299 | Esito positivo (codice HTTP restituito dalla stampante) |
| 1 | File non trovato su Jeedom |
| 2 | Formato file non supportato o invio rifiutato |
| 3 | Comando non riconosciuto da questo tipo di stampante |
| 4 | Stampante non collegata |
| 5 | Comando rifiutato da Jeedom a causa dello stato attuale della stampante |
| 6 | Errore di comunicazione con la stampante |
| altro | Errore restituito dalla stampante (codice HTTP) |

## Informazioni

- La calibrazione e l'aggiornamento del firmware non sono disponibili nel plugin: eseguiteli dalla schermata della stampante.
- Il laser e il CNC possono essere attivati dal pannello Assi fino al 50% della loro potenza. Per quanto riguarda il laser, attivarlo solo in prossimità della macchina, per un breve periodo e con le protezioni adeguate.
- Snapmaker 2.0: la stampa non parte se il sensore del filamento non ne rileva la presenza. In caso di problemi con il sensore, il comando G-code `M412 S0` lo disattiva e `M412 S1` lo riattiva. Se è disattivato, assicurati di avere abbastanza filamento.
- Plugin testato su una Snapmaker 2.0 A350T con i moduli di stampa 3D, laser da 1,6 W e 20 W, CNC e cassonetto. Modelli simili dovrebbero funzionare.

## Assistenza tecnica

- **Il demone non si avvia**: controllare il log `snapmakerd`.
  - *Problemi di comunicazione di rete*: il demone non riesce a connettersi a Jeedom; verificare la configurazione di rete di Jeedom (accesso interno).
  - Errore di socket: la porta del demone è già in uso; sceglierne un'altra nella configurazione del plugin.
- **La stampante non si connette**: controlla l'indirizzo IP e verifica che la stampante sia accesa e raggiungibile da Jeedom (porta 8080 per la Snapmaker 2.0, 7125 per la U1). I log `snapmaker` (Jeedom) e `snapmakerd` (demone) registrano ogni tentativo; imposta il plugin in modalità *debug* per maggiori dettagli.
- **Snapmaker 2.0: la conferma non viene visualizzata sullo schermo**: reimpostare il token nel dispositivo, salvare e ricollegarsi.

Per qualsiasi domanda o suggerimento, aprite un issue sul GitHub del plugin: https://github.com/vampi62/jeedom_snapmaker oppure visitate il forum della Jeedom Community: https://community.jeedom.com/

## Per gli sviluppatori

### Organizzazione del codice

| Elemento | Funzione |
| --- | --- |
| `core/config/machines/common.json` | Comandi comuni a tutti i tipi |
| `core/config/machines/<type>.json` | Definizione di un tipo: etichetta, immagine, widget, estensioni dei file, comandi |
| `core/class/snapmaker.class.php` | Strumenti: creazione di comandi, daemon, callback, file, widget |
| `core/php/snapmaker.inc.php` | Callback del daemon (protetto dalla chiave API) |
| `core/ajax/snapmaker.ajax.php` | File: invio, eliminazione, download, ripristino |
| `core/template/dashboard/<type>.html` | Widget relativo a un tipo di macchina |
| `core/template/dashboard/parts/*.html` | Elementi comuni dei widget: base JS/CSS, connessione, lavori in corso, alimentazione, file, assi, barra di navigazione |
| `resources/snapmakerd/snapmakerd.py` | Daemon: socket unico, distribuzione dei messaggi per stampante |
| `resources/snapmakerd/machines/<type>.py` | Comunicazione con un tipo di macchina |

### Definizione dei comandi (`core/config/machines/*.json`)

Ogni comando è descritto da `logicalId`, `name` (scritto `{{Nom}}`, vedi *Traduzioni*), `type` (`info` / `action`) e `subType`. Chiavi opzionali:

- `unit` ; `visible` (`false` per nascondere il comando al momento della creazione); `repeatEvent` (ripetere eventi identici);
- `daemon` : comando inviato al demone (metodo `cmd_<daemon>` della classe Python);
- `params` : parametri fissi trasmessi al demone (es. `{"tool": 2}`) ; `value` : valore fisso (altrimenti il messaggio, il cursore o il menu a tendina del comando);
- `requireStatus` / `forbidStatus` : stati (`printStatus`) per i quali l'azione è autorizzata / rifiutata;
- `file` : il valore è un nome di file nella directory `data/` della stampante;
- `storeInfo` : il valore inviato viene registrato anche in questo comando info;
- `local` : azione gestita da Jeedom senza il demone (`refreshFiles`, oppure `setInfo` con `info` e `value`).

I comandi mancanti vengono creati ogni volta che si salva la configurazione dell'impianto. Il tipo e il sottotipo dei comandi esistenti vengono aggiornati.

### Aggiungi un tipo di macchina

1. Crea `core/config/machines/<type>.json` (titolo, immagine, `widget`, `fileExtensions`, comandi).
2. Crea il widget `core/template/dashboard/<widget>.html` unendo i frammenti comuni (`#part:core#`, `#part:connection#`, `#part:job#`, `#part:power#`, `#part:files#`, `#part:axes#`, `#part:footer#` (per ultimo).
3. Crea `resources/snapmakerd/machines/<type>.py` : una classe che eredita da `Machine` con `TYPE`, `DEFAULT_PORT`, `open_session()`, `poll()` (dizionario `{logicalId: valeur}`) e i metodi `cmd_<commande>(value, params)`. Dichiararla in `machines/__init__.py`.

### Traduzioni

Il plugin utilizza il meccanismo di traduzione di Jeedom: nessun testo visualizzato è scritto in modo fisso.

- PHP: `__('Texte', __FILE__)` ;
- pagine, codice JavaScript del desktop e modelli di widget: `{{Texte}}` ;
- testi utilizzati dallo script JavaScript di un widget: inseriti in un elemento nascosto (`<span data-sm-text="clé">{{Texte}}</span>` in `parts/core.html`) e letti con `sm.text('clé')` : una traduzione contenente un apostrofo non può compromettere il funzionamento del codice JavaScript;
- file di definizione `core/config/machines/*.json` : `label`, `description` e `name` sono scritti `{{Texte}}` e tradotti utilizzando la chiave del loro file JSON.

Ogni modello e ogni frammento di widget viene tradotto con il proprio percorso (`loadWidgetTemplate()`). I file `core/i18n/*.json` vengono generati dal flusso di lavoro di traduzione di GitHub (push sul ramo `beta`) sulla base di questi testi: non c'è nulla da scrivere a mano.

### Protocollo tra Jeedom e il demone

- Da Jeedom a daemon (una riga JSON per ogni connessione sul socket locale):
  - `{"apikey", "cmd": "printer_add", "id", "config": {"type", "name", "host", "token", "autoconnect"}}` : aggiunta o aggiornamento di una stampante;
  - `{"apikey", "cmd": "printer_remove", "id"}` : rimozione di una stampante;
  - `{"apikey", "cmd": "<commande>", "id", "value", "params", "config"}` : comando per una stampante (`connect` e `disconnect` incluso).
- Demon per Jeedom (callback HTTP):
  - `{"daemonStarted": "1"}` all'avvio: Jeedom restituisce quindi l'elenco delle stampanti attive;
  - `{"devices": {"<id>": {"<logicalId>": valeur}}}` : valori dei comandi info, oppure `token` (token ottenuto tramite Snapmaker 2.0).
