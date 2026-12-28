# Registro de cambios del complemento Snapmaker

>**IMPORTANTE**
>
>Si no hay información sobre la actualización, es porque esta se refiere únicamente a la actualización de la documentación, la traducción o el texto.

# 08/12/2026 (beta)

>**IMPORTANTE**
>
>El puerto del demonio ahora se configura en la configuración del complemento (un único puerto para todas las impresoras). La actualización toma automáticamente el puerto de la primera impresora. Recuerda reiniciar las dependencias si Jeedom te lo solicita.

- un único demonio para todas las impresoras: cada impresora tiene su propia cola de comandos, por lo que el envío de un archivo de gran tamaño ya no bloquea a las demás impresoras ni la consulta de la impresora en cuestión
- puerto y ciclo del demonio en la configuración del complemento (y ya no por dispositivo), reinicio automático del demonio cuando cambian
- tipo de máquina seleccionado al crearla (un botón «Añadir» por tipo) y que no se puede modificar posteriormente
- un widget por tipo de máquina (Snapmaker 2.0 / Snapmaker U1) creado a partir de fragmentos comunes
- Compatibilidad total con la Snapmaker U1: 4 cabezales (temperaturas, valores de consigna, filamento, cabezal activo), cámara (luz, ventiladores, temperatura), capas, estado de Klipper
- comandos descritos en archivos de definición por tipo (core/config/machines), temperaturas y horas en comandos numéricos con unidad
- el demonio ya solo transmite los valores modificados
- Corrección: la llamada de retorno del demonio estaba bloqueada por el archivo .htaccess de core/php
- corrección: varios widgets de Snapmaker en una misma página (envío de archivos a la impresora equivocada)
- corrección: desactivación de la pausa con la puerta abierta, selectores de control de la alimentación externa, imagen de los equipos
- corrección: reanudación de la impresión (boquilla doble, espera a que se caliente antes de reanudar)
- seguridad: ya no se puede acceder a los archivos sin estar conectado a Jeedom; se controlan los nombres de los archivos (ya no es posible utilizar rutas relativas)
- confirmación antes de detener una tarea o eliminar un archivo
- Dependencias: solo se necesita python3-requests (gestionado por Jeedom), Jeedom 4.4 como mínimo
- traducciones: todos los textos pasan por el mecanismo de Jeedom, incluidos los nombres de los comandos y los tipos de dispositivos de los archivos de definición (traducidos con la clave de su archivo JSON)

# 01/09/2024
- Eliminación de los últimos comandos jQuery y sustitución por comandos JavaScript
- Traducción automática disponible en 6 idiomas (fr_FR, en_US, es_ES, de_DE, it_IT, pt_PT)

# 20/04/2024
eliminación de la mayoría de los comandos jQuery para sustituirlos por comandos JavaScript

# 19/01/2024

- tipo genérico que se aplica a los controles de las aplicaciones móviles
- Los comandos de tipo «acción» que requieren un parámetro son ahora de tipo «mensaje» (start, sendfile, settemp, setspeed, setzoffset) para los escenarios
    - Para los comandos «start» y «sendfile», introduce el nombre del archivo que quieras enviar
    - Para los comandos settemp, setspeed y setzoffset, envía el valor que quieras aplicar (sin °C ni mm, solo el número).

# 06/01/2024

- Incorporación de comandos para el módulo de impresión 3D con dos extrusores
- Se ha añadido el comando para los módulos de grabado láser (probado con el módulo de 1600 mW); el módulo de 20 W no es reconocido correctamente por la API de Snapmaker.
- eliminación del cron 30
- La imagen predeterminada para los archivos y el widget ya no da problemas con los archivos procedentes de otros programas de corte distintos de Luban

# 06/09/2023

- notificación de recepción del pedido
- Mostrar un mensaje mientras se carga un archivo en la impresora

# 30/08/2023

- botón para crear un archivo de reanudación si se ha interrumpido la impresión (en la lista de archivos, selecciona el que estás imprimiendo) (¡no vuelvas al inicio ni retires la impresión de la bandeja!)

# 26/08/2023

- Si ha configurado la alimentación de su máquina, puede programar el apagado de la impresora una vez finalizado el trabajo.
- Configurar el «workorigin» para el módulo CNC y láser
- Selección automática del puerto que utilizará el demonio para cada Snapmaker

# 23/08/2023

- cargar archivos NC y CNC en el complemento
- Añadir información sobre los archivos seleccionados (tiempo de trabajo, si es un módulo giratorio, tipo de máquina, tipo de herramienta)
- bloqueo de los botones si la impresora no está conectada
- bloqueo del botón «Start» si el archivo seleccionado no es compatible con la máquina (tipo de herramienta, tipo de máquina, módulo rotativo)

# 20/08/2023

- publicación del complemento
