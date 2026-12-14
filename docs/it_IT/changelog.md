# Registro delle modifiche del plugin Snapmaker

>**IMPORTANTE**
>
>Se non sono presenti informazioni sull'aggiornamento, significa che si tratta esclusivamente di un aggiornamento della documentazione, della traduzione o del testo.

# 08/12/2026 (beta)

>**IMPORTANTE**
>
>La porta del demone può ora essere configurata nelle impostazioni del plugin (una sola porta per tutte le stampanti). L'aggiornamento riprende automaticamente la porta della prima stampante. Ricordatevi di riavviare le dipendenze se Jeedom lo richiede.

- un unico demone per tutte le stampanti: ogni stampante ha la propria coda di comandi, l'invio di un file di grandi dimensioni non blocca più le altre stampanti né l'interrogazione della stampante interessata
- porta e ciclo del demone nella configurazione del plugin (e non più per dispositivo), riavvio automatico del demone quando cambiano
- tipo di macchina selezionato al momento della creazione (un pulsante "Aggiungi" per ogni tipo) e non modificabile in seguito
- un widget per ogni tipo di macchina (Snapmaker 2.0 / Snapmaker U1) realizzato a partire da frammenti comuni
- supporto completo per Snapmaker U1: 4 testine (temperature, valori di riferimento, filamento, testina attiva), camera di stampa (illuminazione, ventole, temperatura), strati, stato di Klipper
- comandi descritti in file di definizione per tipo (core/config/machines), temperature e tempi espressi in comandi numerici con unità di misura
- il demone ora riporta solo i valori modificati
- correzione: il callback del demone era bloccato dal file .htaccess di core/php
- correzione: più widget Snapmaker sulla stessa pagina (invio del file alla stampante sbagliata)
- correzione: disattivazione della pausa "porta aperta", selettori di comando dell'alimentazione esterna, immagine delle apparecchiature
- correzione: ripresa della stampa (doppio ugello, attesa del riscaldamento prima di riprendere)
- sicurezza: i file non sono più accessibili senza essere connessi a Jeedom, nomi dei file controllati (non sono più possibili percorsi relativi)
- conferma prima di interrompere un'operazione o eliminare un file
- dipendenze: è necessario solo python3-requests (gestito da Jeedom), Jeedom 4.4 o versione successiva
- traduzioni: tutti i testi passano attraverso il meccanismo di Jeedom, compresi i nomi dei comandi e i tipi di dispositivo presenti nei file di definizione (tradotti utilizzando la chiave del relativo file JSON)

# 01/09/2024
- eliminazione degli ultimi comandi jQuery e sostituzione con comandi JavaScript
- traduzione automatica disponibile in 6 lingue (fr_FR, en_US, es_ES, de_DE, it_IT, pt_PT)

# 20/04/2024
eliminazione della maggior parte dei comandi jQuery per sostituirli con comandi JavaScript

# 19/01/2024

- tipo generico da applicare ai comandi per le app mobili
- i comandi di tipo "azione" che richiedono un parametro sono ora di tipo "messaggio" (start, sendfile, settemp, setspeed, setzoffset) per gli scenari
    - per i comandi start e sendfile, inserire il nome del file che si desidera inviare
    - per i comandi settemp, setspeed e setzoffset, inviare il valore che si desidera applicare (senza °C, mm, solo il numero)

# 06/01/2024

- aggiunta dei comandi per il modulo di stampa 3D con 2 estrusori
- aggiunta del comando per i moduli di incisione laser (testato con il modulo da 1600 mW); il modulo da 20 W non viene riconosciuto correttamente dall'API di Snapmaker
- eliminazione del cron 30
- l'immagine predefinita per i file e il widget non causa più blocchi con i file provenienti da slicer diversi da Luban

# 06/09/2023

- notifica di restituzione dell'ordine
- visualizzazione di un messaggio durante il caricamento di un file sulla stampante

# 30/08/2023

- pulsante per creare un file di ripresa se la stampa è stata interrotta (nell'elenco dei file, selezionare quello che si sta stampando) (! non tornare alla posizione iniziale né spostare la stampa dal vassoio)

# 26/08/2023

- Se avete configurato l'alimentazione della vostra macchina, potete programmare lo spegnimento della stampante una volta terminato il lavoro.
- configurare il "workorigin" per il modulo CNC e laser
- selezione automatica della porta utilizzata dal demone per ogni Snapmaker

# 23/08/2023

- caricare file NC e CNC nel plugin
- aggiunta di informazioni sui file selezionati (tempo di lavorazione, se modulo rotante, tipo di macchina, tipo di utensile)
- blocco dei pulsanti se la stampante non è collegata
- blocco del pulsante "Start" se il file selezionato non è compatibile con la macchina (tipo di utensile, tipo di macchina, modulo rotante)

# 20/08/2023

- pubblicazione del plugin
