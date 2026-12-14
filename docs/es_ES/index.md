# Complemento Snapmaker

El complemento Snapmaker permite controlar una o varias impresoras Snapmaker desde Jeedom:

- supervisar el estado de la impresora (conexión, trabajo en curso, progreso, temperaturas, módulos...);
- almacenar los archivos de impresión en Jeedom, enviarlos a la impresora e iniciar un trabajo;
- ajustar los parámetros (temperaturas, velocidad, desplazamiento Z...), mover los ejes, enviar código G;
- cortar la alimentación de la impresora al finalizar el trabajo (con un enchufe conectado);
- Reanudar una impresión 3D interrumpida (Snapmaker 2.0, función experimental).

## Dispositivos compatibles

| Tipo | Modelos | Comunicación |
| --- | --- | --- |
| **Snapmaker 2.0 (serie A)** | A150, A250, A350 y variantes T, módulos de impresión 3D (1 o 2 boquillas), láser, CNC, caja, módulo giratorio | API HTTP de Snapmaker, puerto 8080, token validado en la pantalla de la impresora |
| **Snapmaker U1 (Klipper)** | U1 (cambiador de herramientas de 4 cabezales) | API Moonraker, puerto 7125 |

Cada tipo tiene sus propios comandos y su propio widget.

## Requisitos previos e instalación

- Jeedom 4.4 o superior.
- Dependencia: `python3-requests`, instalada automáticamente por Jeedom (bloque **Dependencias** de la página del complemento).
- Jeedom y las impresoras deben estar en la misma red. Se recomienda asignar una dirección IP fija (asignación DHCP reservada) a cada impresora.

## Configuración del complemento

Página **Complementos → Gestión de complementos → Snapmaker**:

- **Puerto del demonio** (12100 por defecto): puerto TCP local que utiliza Jeedom para enviar los comandos al demonio. Debe estar libre. Solo se utiliza un puerto, independientemente del número de impresoras.
- **Ciclo de envío a Jeedom** (0,5 s por defecto): el demonio recopila los valores de todas las impresoras y los transmite a Jeedom a este ritmo.

El demonio se reinicia automáticamente cuando cambia alguno de estos valores.

### Un único servicio para todas las impresoras

El complemento utiliza un único demonio (`snapmakerd`). En este demonio, cada impresora tiene sus propias tareas:

- una tarea de conexión y consulta del estado;
- una cola de órdenes, que se ejecutan por orden de llegada.

Una operación larga, como el envío de un archivo de gran tamaño a una impresora, solo ocupa la cola de esa impresora. Las demás impresoras siguen siendo consultadas y controladas con normalidad. Durante un envío, la consulta de la impresora en cuestión también continúa.

El demonio solo envía a Jeedom los valores que han cambiado, además de un envío completo cada 5 minutos.

## Añadir una impresora

1. En la página del complemento, haz clic en la ficha **Añadir** correspondiente al tipo de tu máquina (*Añadir Snapmaker 2.0* o *Añadir Snapmaker U1*).
2. Asigna un nombre al dispositivo.
3. Introduce los parámetros y guarda los cambios.

> **El tipo de máquina se selecciona al crearla y ya no se puede modificar**: los controles y el widget dependen de él. Para otro tipo de máquina, crea un nuevo equipo.

Configuración de la impresora:

- **Dirección IP**: dirección IP (o nombre de host) de la impresora.
- **Token** (solo Snapmaker 2.0): se rellena automáticamente la primera vez que te conectas. El botón «Borrar» lo reinicia. A continuación, guarda los cambios y vuelve a conectar la impresora para solicitar una nueva autorización.

Fuente de alimentación externa (opcional), si la impresora está enchufada a una toma de corriente:

- **Estado del enchufe**: comando de información (0 o 1) del enchufe.
- **Comando «on»** / **Comando «off»**: comandos que activan la toma de corriente. El comando «off» también sirve para el apagado automático.

Al duplicar un equipo, se conserva el tipo de máquina, pero no el identificador.

## Primera conexión

### Snapmaker 2.0

1. Enciende la impresora y, a continuación, haz clic en **Conectar** en el widget.
2. El widget muestra *Confirme la conexión en la pantalla de la impresora*: acepte la solicitud en la pantalla táctil.
3. El token se registra automáticamente. Las siguientes conexiones ya no requieren validación.

Si la impresora rechaza el token registrado (por ejemplo, tras un reinicio), el complemento vuelve a solicitar automáticamente una autorización.

### Snapmaker U1

La API Moonraker de la impresora debe estar accesible en el puerto 7125. Haz clic en **Conectar**: no es necesario realizar ninguna validación.

## El widget

Tres paneles, a los que se puede acceder mediante los iconos situados en la parte inferior derecha del widget:

- **Menú**: estado y ajustes de la impresora, organizados en secciones desplegables (haz clic en el título de una sección).
- **Archivos**: archivos almacenados en Jeedom.
- **Ejes**: desplazamientos manuales y consola G-code. Este panel está disponible cuando la impresora está conectada y en reposo (también en pausa para la U1).

El icono situado en la parte superior derecha del widget actualiza la lista de archivos.

### Sección «Impresora» (común)

- Conexión / desconexión y reconexión automática.
- Estado de la impresora.
- Durante un trabajo: pausa, reanudación, parada (con confirmación), archivo en curso, progreso, tiempo transcurrido y tiempo restante.
- Instrucciones sobre velocidad y desplazamiento Z. Ajusta el valor con **-** / **+** (o introdúcelo) y, a continuación, confirma con el botón verde.

### Snapmaker 2.0

- **Módulos**: herramienta montada, caja, módulo giratorio, botón de parada de emergencia, purificador de aire.
- **Herramienta**: pantalla adaptada a la herramienta montada.
  - Impresión 3D: temperaturas y valores de referencia de la bandeja y la boquilla (o las dos boquillas), filamento, carga y descarga.
  - Láser: cámara, potencia, distancia focal, errores.
- **Caja** (si la hay): luz, ventilación, pausa si la puerta está abierta, estado de la puerta.
- **Ejes**: X, Y, Z, extrusor(es), eje B si hay un módulo giratorio. Para el láser y el CNC: ajuste de la potencia (del 10 al 50 %), definición del origen de trabajo y retorno a dicho origen.

### Snapmaker U1

- **Cabezales**: para cada uno de los 4 cabezales (T0 a T3), temperatura y valor de consigna, tipo y color del filamento, alerta si no se detecta ningún filamento. Un botón activa el cabezal; el cabezal activo aparece resaltado.
- Placa: temperatura y valor de consigna. Carga y descarga del filamento (macros `LOAD_FILAMENT` / `UNLOAD_FILAMENT` del firmware).
- **Caja**: temperatura, iluminación, velocidad del ventilador de la habitación y del ventilador de la caja.
- Capa actual / número de capas durante un trabajo.
- Una barra roja indica un estado anómalo de Klipper (parada de emergencia, error...).

### Alimentación (común)

Si hay un enchufe inteligente configurado: estado del enchufe, botones **Encender** / **Apagar**. No se permite apagar el enchufe mientras se está realizando una tarea.

## Archivos

- **Añadir un archivo**: envío de un archivo a Jeedom (500 MB como máximo). Formatos admitidos: `.gcode`, `.nc`, `.cnc` (Snapmaker 2.0) y `.gcode` (U1).
- Selecciona un archivo de la lista para ver su información, extraída de la cabecera del archivo: duración estimada, número de líneas, tipo, herramienta y eje giratorio.
- **Iniciar**: envía el archivo a la impresora e inicia el trabajo. Este botón solo está activo si la impresora está conectada, en reposo y si el archivo corresponde a la herramienta montada (Snapmaker 2.0).
- **Enviar a la impresora**: copia el archivo en la impresora sin iniciar el trabajo de impresión.
- **Descargar** / **Eliminar**.

Los archivos se almacenan en el directorio `data/` del complemento. Solo son accesibles para los usuarios que hayan iniciado sesión en Jeedom.

### Reanudación de una impresión interrumpida (Snapmaker 2.0, experimental)

Tras un corte (por ejemplo, de corriente) durante una impresión en 3D:

1. No toques los ejes de la impresora, para no desplazar el punto de reanudación.
2. El archivo impreso debe aparecer siempre en la lista y la impresora debe estar **desconectada** de Jeedom.
3. Selecciona este archivo y haz clic en **Recuperar**.
4. El complemento crea el archivo `reprise_<nom du fichier>`. Este restablece las temperaturas (mientras se calienta la impresora), la extrusión y el grosor de la capa interrumpida, y luego reanuda la impresión desde la línea en la que se detuvo.
5. Conecta la impresora y abre el archivo `reprise_...`. Esté atento al inicio de la recuperación.

## Reconexión automática y apagado automático

- **Reconexión automática**: si está activada, Jeedom vuelve a intentar la conexión cada minuto mientras la impresora esté desconectada (impresora apagada y luego encendida de nuevo, corte de red...).
- **Apagado automático** (sección «Alimentación», durante un trabajo): al finalizar el trabajo, Jeedom desconecta la impresora y, a continuación, la apaga mediante el comando «off» del enchufe. A continuación, la opción se desactiva automáticamente.

## Controles

Los comandos de acción del subtipo *mensaje* esperan un valor en el campo «mensaje». Para los escenarios:

- `start` y `sendfile` : nombre del archivo (tal y como aparece en la lista);
- Instrucciones: solo el valor, sin unidad (`210`, `0.05`...).

Algunas acciones se rechazan en función del estado de la impresora, indicado en la columna *Condición* (`IDLE` en reposo, `RUNNING` en desarrollo, `PAUSED` (en pausa). Un rechazo se indica con el código 5 en `returnstatus`.

Los comandos creados con una versión anterior conservan su nombre; los nombres que aparecen a continuación corresponden a los nuevos dispositivos.

### Comandos comunes

| Información | Nombre | Valor |
| --- | --- | --- |
| `statusconnect` | Estado de conexión | 0 desconectada, 1 conectada, 2 en espera de validación |
| `printStatus` | Imprimir estado | `IDLE`, `RUNNING`, `PAUSED`... |
| `autoconnect` | Reconexión automática | 0 / 1 |
| `autoshutdown` | Apagado automático | 0 / 1 |
| `returnstatus` | Devolución de pedidos | `<commande> : <code>`, ver más abajo |
| `filelist` | Lista de archivos | JSON |
| `fileName` | Archivo actual | texto |
| `progress` | Avances | digital, de 0 a 1 |
| `elapsedTime` | Tiempo transcurrido | digital (s) |
| `remainingTime` | Tiempo restante | digital (s) |
| `estimatedTime` | Duración estimada | digital (s) |
| `heatedBedTemperature` | Temperatura de la bandeja | digital (°C) |
| `heatedBedTargetTemperature` | Temperatura de la bandeja | digital (°C) |
| `offsetZ` | Desplazamiento Z | digital (mm) |
| `homed` | Hecho a medida | `true` / `false` |
| `led` | Iluminación | 0 a 100 |

| Acción | Nombre | Subtipo | Condición |
| --- | --- | --- | --- |
| `refresh` | Actualizar (lista de archivos) | otros | |
| `connect` / `disconnect` | Conectar / Desconectar | otros | |
| `setautoconnect` / `unsetautoconnect` | Activar/desactivar la reconexión automática | otros | |
| `setautoshutdown` / `unsetautoshutdown` | Activar/desactivar el apagado automático | otros | |
| `start` | Iniciar un archivo | mensaje | si está inactivo |
| `sendfile` | Enviar un archivo | mensaje | si está inactivo |
| `pause` | Pausa | otro | si RUNNING |
| `resume` | Reanudar | otro | si está en PAUSA |
| `stop` | Detener | otro | excepto IDLE |
| `reload` / `unload` | Cargar/descargar el filamento | otros | excepto RUNNING |
| `settempbed` | Ajustar el valor de consigna de la meseta | mensaje | |
| `setzoffset` | Ajustar el desplazamiento Z | mensaje | |
| `setlight` / `unsetlight` | Encender/apagar la luz | otros | |

### Snapmaker 2.0

| Información | Nombre | Valor |
| --- | --- | --- |
| `headType` | Tipo de cabezal | 1 impresión 3D, 2 CNC, 3/4/6/7 láser, 5 impresión 3D con 2 boquillas |
| `toolHead` | Herramienta | texto |
| `hasEnclosure` | Caja presente | `true` / `false` |
| `nozzleTemperature` / `nozzleTargetTemperature` | Temperatura / valor de consigna de la boquilla | digital (°C) |
| `nozzleTemperature1` / `nozzleTargetTemperature1` | Temperatura / valor de consigna de la boquilla 1 | digital (°C) |
| `nozzleTemperature2` / `nozzleTargetTemperature2` | Temperatura / valor de consigna de la boquilla 2 | digital (°C) |
| `isFilamentOut` | Falta filamento | `true` / `false` |
| `saveworkSpeed` | Velocidad de trabajo | digital (%), último valor de consigna enviado |
| `totalLines` / `currentLine` | Número de líneas / línea actual | digital |
| `laserCamera`, `laserPower`, `laserFocalLength`, `laser10WErrorState` | Módulo láser | texto |
| `enclosure`, `rotaryModule`, `emergencyStopButton`, `airPurifier` | Módulos disponibles | `true` / `false` |
| `isEnclosureDoorOpen`, `doorSwitchCount`, `stopIfEnclosureDoorOpen`, `isReady`, `isDoorEnabled` | Cuadro | texto |
| `fan` | Ventilación con caja | 0 / 1 |

| Acción | Nombre | Subtipo | Condición |
| --- | --- | --- | --- |
| `execcomande` | Enviar un comando G-code | mensaje | si está inactivo |
| `settempnozzle` | Ajustar el valor de consigna de la boquilla | mensaje | |
| `settempnozzle1` / `settempnozzle2` | Ajustar el valor de consigna de la boquilla 1 / 2 | mensaje | |
| `setspeed` | Ajustar la velocidad de trabajo | mensaje | |
| `setfan` / `unsetfan` | Encender/apagar la ventilación | otros | |
| `setpauseifopen` / `unsetpauseifopen` | Activar/desactivar la pausa con la puerta abierta | otros | |

### Snapmaker U1

| Información | Nombre | Valor |
| --- | --- | --- |
| `klipperState` | Estado de impresión de Klipper | `standby`, `printing`, `paused`, `complete`, `cancelled`, `error` |
| `klippyState` | Estado de Klipper | `ready`, `startup`, `shutdown`, `error` |
| `currentLayer` / `totalLayers` | Capa actual / número de capas | digital |
| `activeExtruder` | Cabezal activo | digital, 1 a 4 (1 = T0) |
| `nozzleTemperature1` en `4` | Temperatura de las boquillas 1 a 4 | digital (°C) |
| `nozzleTargetTemperature1` en `4` | Temperatura de consigna de las boquillas 1 a 4 | digital (°C) |
| `filamentType1` en `4` | Filamento para cabezales 1 a 4 | texto (PLA, PETG...) |
| `filamentColor1` en `4` | Color del filamento de los cabezales 1 a 4 | `#RRGGBB` |
| `filamentDetected1` en `4` | Se ha detectado filamento en los cabezales 1 a 4 | `true` / `false` |
| `chamberTemperature` | Temperatura del armario | digital (°C) |
| `speedFactor` | Velocidad | digital (%) |
| `fanSpeed` | Ventilador de habitación | digital (%) |
| `chamberFanSpeed` | Ventilador de caja | digital (%) |

| Acción | Nombre | Subtipo | Condición |
| --- | --- | --- | --- |
| `execcomande` | Enviar un comando G-code | mensaje | excepto RUNNING |
| `settempnozzle1` en `4` | Ajustar el valor de consigna de las boquillas 1 a 4 | mensaje | |
| `selecttool` | Seleccionar el cabezal (1 a 4) | mensaje | excepto RUNNING |
| `setspeed` | Ajustar la velocidad (%) | mensaje | |
| `setfanspeed` | Ajustar el ventilador de la habitación (0 a 100 %) | mensaje | |
| `setchamberfan` | Ajustar el ventilador del cajón (0 a 100 %) | mensaje | |

### Códigos de devolución (`returnstatus`)

El control `returnstatus` toma el valor `<commande> : <code>` después de cada acción. El widget muestra la notificación correspondiente.

| Código | Significado |
| --- | --- |
| 200 a 299 | Éxito (código HTTP devuelto por la impresora) |
| 1 | Archivo no encontrado en Jeedom |
| 2 | Formato de archivo no compatible o envío rechazado |
| 3 | Comando no reconocido por este tipo de impresora |
| 4 | Impresora no conectada |
| 5 | Comando rechazado por Jeedom debido al estado actual de la impresora |
| 6 | Error de comunicación con la impresora |
| otro | Error devuelto por la impresora (código HTTP) |

## Información

- La calibración y la actualización del firmware no están disponibles en el complemento: realícelas desde la pantalla de la impresora.
- El láser y el CNC se pueden activar desde el panel «Ejes» hasta el 50 % de su potencia. En el caso del láser, actívalo solo cerca de la máquina, durante un breve periodo de tiempo y con las protecciones adecuadas.
- Snapmaker 2.0: la impresión no se inicia si el sensor de filamento no detecta filamento. En caso de problemas con el sensor, el comando G-code `M412 S0` lo desactiva y `M412 S1` lo reactiva. Si está desactivado, asegúrate de que tienes suficiente filamento.
- Complemento probado en una Snapmaker 2.0 A350T con los módulos de impresión 3D, láser de 1,6 W y 20 W, CNC y caja. Los modelos similares deberían funcionar.

## Solución de problemas

- **El demonio no se inicia**: consulta el registro `snapmakerd`.
  - *Problemas de comunicación en red*: el demonio no consigue conectarse a Jeedom; comprueba la configuración de red de Jeedom (acceso interno).
  - Error de socket: el puerto del demonio ya está en uso; elige otro en la configuración del complemento.
- **La impresora no se conecta**: comprueba la dirección IP y que la impresora esté encendida y sea accesible desde Jeedom (puerto 8080 para la Snapmaker 2.0, 7125 para la U1). Los registros `snapmaker` (Jeedom) y `snapmakerd` (demonio) detalla cada intento; pon el complemento en modo *debug* para obtener más detalles.
- **Snapmaker 2.0: la confirmación no aparece en la pantalla**: reinicia el token en el dispositivo, guarda los cambios y vuelve a conectarte.

Si tienes alguna pregunta o sugerencia, abre una incidencia en el GitHub del complemento: https://github.com/vampi62/jeedom_snapmaker o visita el foro de la comunidad Jeedom: https://community.jeedom.com/

## Para desarrolladores

### Organización del código

| Elemento | Función |
| --- | --- |
| `core/config/machines/common.json` | Mandos comunes a todos los tipos |
| `core/config/machines/<type>.json` | Definición de un tipo: etiqueta, imagen, widget, extensiones de archivo, comandos |
| `core/class/snapmaker.class.php` | Equipamiento: creación de comandos, demonio, callback, archivos, widget |
| `core/php/snapmaker.inc.php` | Llamada de retorno del demonio (protegida por la clave API) |
| `core/ajax/snapmaker.ajax.php` | Archivos: envío, eliminación, descarga, recuperación |
| `core/template/dashboard/<type>.html` | Widget de un tipo de máquina |
| `core/template/dashboard/parts/*.html` | Fragmentos comunes de los widgets: base JS/CSS, conexión, trabajo en curso, alimentación, archivos, ejes, barra de navegación |
| `resources/snapmakerd/snapmakerd.py` | Demonio: socket único, distribución de mensajes por impresora |
| `resources/snapmakerd/machines/<type>.py` | Comunicación con un tipo de máquina |

### Definición de los comandos (`core/config/machines/*.json`)

Cada comando se describe mediante `logicalId`, `name` (escrito `{{Nom}}`, véase *Traducciones*), `type` (`info` / `action`) y `subType`. Claves opcionales:

- `unit` ; `visible` (`false` para ocultar el comando al crearlo); `repeatEvent` (repetir los mismos eventos);
- `daemon` : comando enviado al demonio (método `cmd_<daemon>` de la clase Python);
- `params` : parámetros fijos transmitidos al demonio (p. ej., `{"tool": 2}`) ; `value` : valor fijo (si no, el mensaje, el control deslizante o el menú desplegable del comando);
- `requireStatus` / `forbidStatus` : estados (`printStatus`) para los que se autoriza o se deniega la acción;
- `file` : el valor es un nombre de archivo del directorio `data/` de la impresora;
- `storeInfo` : el valor enviado también se registra en este comando «info»;
- `local` : acción gestionada por Jeedom sin el demonio (`refreshFiles`, o `setInfo` con `info` y `value`).

Los comandos que faltan se crean cada vez que se guarda la configuración del equipo. Se actualizan el tipo y el subtipo de los comandos existentes.

### Añadir un tipo de máquina

1. Crear `core/config/machines/<type>.json` (texto, imagen, `widget`, `fileExtensions`, controles).
2. Crear el widget `core/template/dashboard/<widget>.html` al reunir los fragmentos comunes (`#part:core#`, `#part:connection#`, `#part:job#`, `#part:power#`, `#part:files#`, `#part:axes#`, `#part:footer#` (por último).
3. Crear `resources/snapmakerd/machines/<type>.py` : una clase que hereda de `Machine` con `TYPE`, `DEFAULT_PORT`, `open_session()`, `poll()` (dict `{logicalId: valeur}`) y los métodos `cmd_<commande>(value, params)`. Declararla en `machines/__init__.py`.

### Traducciones

El complemento utiliza el mecanismo de traducción de Jeedom: ningún texto que se muestra está escrito de forma fija.

- PHP: `__('Texte', __FILE__)` ;
- páginas, código JS del escritorio y plantillas de widgets: `{{Texte}}` ;
- textos utilizados por el JS de un widget: colocados en un elemento oculto (`<span data-sm-text="clé">{{Texte}}</span>` en `parts/core.html`) y leídos con `sm.text('clé')` : una traducción que contenga un apóstrofo no puede romper el código JS;
- archivos de definición `core/config/machines/*.json` : `label`, `description` y `name` están escritos `{{Texte}}` y traducidos con la clave de su archivo JSON.

Cada plantilla y cada fragmento de widget se traduce con su propia ruta (`loadWidgetTemplate()`). Los archivos `core/i18n/*.json` se generan mediante el flujo de trabajo de traducción de GitHub (push en la rama `beta`) a partir de estos textos: no hay que escribir nada a mano.

### Protocolo entre Jeedom y el demonio

- Jeedom a daemon (una línea JSON por conexión en el socket local):
  - `{"apikey", "cmd": "printer_add", "id", "config": {"type", "name", "host", "token", "autoconnect"}}` : añadir o actualizar una impresora;
  - `{"apikey", "cmd": "printer_remove", "id"}` : retirada de una impresora;
  - `{"apikey", "cmd": "<commande>", "id", "value", "params", "config"}` : comando para una impresora (`connect` y `disconnect` (incluido).
- Demonio hacia Jeedom (callback HTTP):
  - `{"daemonStarted": "1"}` al iniciarse: Jeedom devuelve entonces la lista de impresoras activas;
  - `{"devices": {"<id>": {"<logicalId>": valeur}}}` : valores de los comandos «info», o `token` (ficha obtenida con la Snapmaker 2.0).
