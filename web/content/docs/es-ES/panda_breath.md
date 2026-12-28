---
title: "Calentador de cámara DragonBreath y Panda Breath"
---

# Calentador de cámara {#chamber-heater}

La Snapmaker U1 puede controlar un calentador de cámara externo mediante Klipper, utilizando la placa [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) con uno de estos dos firmwares:

- **[DragonBreath](#dragonbreath): recomendado.** Firmware abierto de la comunidad instalado
  en la placa Panda Breath. Se mantiene activamente, incluye un modelo de seguridad en el dispositivo y es la opción en la que se estandariza este firmware.
- **[Panda Breath](#panda-breath).** Firmware original de BIQU, controlado mediante su
  API WebSocket.

Ambos utilizan un calentador de cámara PTC de 300 W con filtración de aire HEPA y carbón, y ambos se presentan a Klipper como un `heater_generic` estándar, por lo que los comandos de temperatura de cámara del laminador (`M141`/`M191`) funcionan directamente. **Solo se puede activar uno a la vez.**

Si ya tienes un Panda Breath, existe una [migración](#migrating-from-panda-breath-no-usb) sin USB que lo convierte en DragonBreath mediante Wi-Fi.

## Riesgos y garantía {#risks-and-warranty}

> Se aplican a **ambos** calentadores de cámara: son consecuencia de usar una cámara
> caliente en la U1, no de un dispositivo concreto.

### Garantía {#warranty}

La instalación y el uso de un calentador de cámara elevan considerablemente las temperaturas de funcionamiento sostenidas dentro del recinto. Esto acelera el desgaste de la electrónica, los motores y otros componentes más allá de sus condiciones nominales. Es poco probable que la garantía cubra los daños causados por el aumento de la carga térmica. **Úsalo bajo tu propia responsabilidad.**

### Sobrecalentamiento de la placa base {#motherboard-overheating}

La placa base de la U1 no tiene suficiente margen térmico para mantener temperaturas elevadas en la cámara. Hay casos documentados de sobrecalentamiento de la placa base que causan fallos durante la impresión. El procesador principal RK3562 comienza a reducir su rendimiento por temperatura a 85 °C, lo que perjudica el rendimiento en tiempo real de Klipper y provoca errores de movimiento o comunicación.

**Se requiere refrigeración activa adicional en la placa base antes de usar un calentador de cámara.**

Soluciones de refrigeración imprimibles disponibles en MakerWorld:

- [Soporte del ventilador de refrigeración de la placa base MCU de Snapmaker U1](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder): cubre toda la placa base, incluido el procesador principal RK3562 (**recomendado**).
- [Refrigeración de controladores en Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015): solo refrigera los controladores de motores paso a paso; **no** cubre el procesador principal RK3562 y no es suficiente por sí sola.

Véase también: [Vista general rápida de modificaciones de ventiladores para Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/): hilo de la comunidad sobre otros enfoques de modificación de ventiladores (pendientes de evaluación).

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) es un firmware abierto de la comunidad para la placa Panda Breath. Controla el mismo calentador PTC y ventilador de filtración, añade un modelo de seguridad en el dispositivo (comprobaciones de sensores, límite de temperatura objetivo, reducción de potencia del elemento, apagado por sobretemperatura, flujo de aire de enfriamiento y vigilancia de las comunicaciones) y se integra con Klipper como `heater_generic`.

> ⚠️ **Seguridad.** DragonBreath controla un calentador **conectado a la red eléctrica** y se distribuye **sin
> garantía**. Un fallo podría causar sobrecalentamiento, incendio o daños. Úsalo bajo tu propia responsabilidad
> y **nunca lo dejes funcionando sin supervisión.** Se requiere refrigeración adicional de la placa base; consulta
> [Riesgos y garantía](#risks-and-warranty).

## Requisitos previos {#prerequisites}

1. **Instala refrigeración para la placa base**; consulta [Riesgos y garantía](#risks-and-warranty).
2. Una placa Panda Breath **con el firmware DragonBreath instalado y configurada** en
   tu red; consulta [Configuración del dispositivo](#device-setup) o [migra](#migrating-from-panda-breath-no-usb) un Panda Breath existente.
3. Una **reserva DHCP estática** para el dispositivo DragonBreath: Klipper se conecta a él por dirección IP
   en cada impresión, por lo que su IP no debe cambiar.

## Activación {#enabling}

En la interfaz web de Firmware Config, en `http://<printer-ip>/firmware-config/`, abre **Integrations → PandaBreath / DragonBreath Chamber Heater** y elige **DragonBreath (Recommended)**.

Se te pedirá que:

- leas y aceptes la advertencia escribiendo **`I UNDERSTAND`**, y
- introduzcas la **dirección IP** del dispositivo DragonBreath.

Al activarlo se escribe la configuración de Klipper y se reinicia Klipper. Esto **no** modifica el dispositivo: DragonBreath mantiene su propia conexión con la impresora (consulta [Uso](#usage)), por lo que el dispositivo ya debe tener el firmware instalado y estar configurado.

> Si hay un Panda Breath activado, ambos son incompatibles: primero establece el
> ajuste en **Disabled** o utiliza
> [Migrar a DragonBreath](#migrating-from-panda-breath-no-usb).

![Ajuste del calentador de cámara DragonBreath](screenshots/dragonbreath-setting.png)

## Migración desde Panda Breath (sin USB) {#migrating-from-panda-breath-no-usb}

Si ya hay un Panda Breath configurado, Firmware Config ofrece la acción **Migrate to DragonBreath**, que lo convierte mediante Wi-Fi, sin USB ni instalación manual del firmware:

1. Instala el firmware DragonBreath incluido en la partición OTA **inactiva** de la placa
   y reinicia en ella. El firmware original permanece en la otra partición, por lo que el cambio es **reversible**.
2. Los ajustes de Wi-Fi y Moonraker se **conservan** de la configuración original durante
   el primer arranque, por lo que el dispositivo vuelve a conectarse a la red sin configurarlo de nuevo.
3. Se elimina la vinculación de Panda y se escribe la configuración de Klipper para DragonBreath
   en su lugar.

![Migrar a DragonBreath](screenshots/dragonbreath-migrate.png)

Para revertirlo, inicia el dispositivo en su partición original: **Settings → Maintenance → Boot inactive slot** en el dispositivo (funciona hasta que la siguiente actualización del firmware DragonBreath sobrescriba esa partición).

## Configuración del dispositivo {#device-setup}

Si no vas a migrar, configura el dispositivo directamente:

1. **Instala DragonBreath.** En la interfaz web **original** de Panda Breath, abre **Firmware
   Update** y carga `dragonbreath-<version>.bin` desde las [versiones de DragonBreath](https://github.com/plastikman/DragonBreath/releases). El firmware original lo escribe en la partición inactiva y reinicia en ella.
2. **Wi-Fi.** DragonBreath conserva las credenciales Wi-Fi de la configuración original
   durante el primer arranque. Si no puede conectarse (por ejemplo, porque cambió la red), inicia un punto de acceso **`DragonBreath_XXXX`** (contraseña **`987654321`**); conéctate a él y la página de configuración se abrirá automáticamente, o navega a `http://192.168.4.1`.
3. **Fuente de control.** En la página **`/setup`** del dispositivo (también disponible en el portal del punto de acceso), establece
   **Control source** en **Klipper / Moonraker** (predeterminado) e introduce el host Moonraker de tu impresora. Solo se puede elegir una fuente: las demás (Bambu, Home Assistant, Klipper-MQTT) son incompatibles entre sí.
4. **DHCP estático.** Reserva la IP del dispositivo; Klipper se conecta a él por IP en cada
   impresión.

Para consultar toda la documentación del dispositivo, visita el [repositorio de DragonBreath](https://github.com/plastikman/DragonBreath).

## Archivo de configuración {#configuration-file}

Al activarlo se escribe una configuración de conexión que puedes modificar:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Edítala en Fluidd/Mainsail o mediante SSH para cambiar la IP o el puerto y reinicia Klipper:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` solo es necesario si configuras un **token de control** en el dispositivo (almacenado en la
  NVS del dispositivo); Klipper lo envía como cabecera `X-DragonBreath-Auth`. Déjalo comentado salvo que hayas configurado uno.
- El propio calentador se define en un archivo **gestionado por el firmware**
  (`dragonbreath_heater.cfg`) que se incluye automáticamente. **No lo edites**: se sobrescribe al actualizar el firmware. Limita la temperatura objetivo configurable de la cámara a **70 °C**, un límite fijo impuesto por el firmware DragonBreath.

## Uso {#usage}

DragonBreath aparece en Fluidd/Mainsail como un calentador de cámara (`heater_generic dragonbreath`) y un interruptor de filtración. Usa G-code estándar:

| Comando | Efecto |
|---------|--------|
| `M141 S45` | Establecer la temperatura objetivo de la cámara en 45 °C |
| `M191 S45` | Establecer la temperatura objetivo de la cámara en 45 °C y esperar hasta alcanzarla |
| `M141 S0` | Apagar el calentamiento de la cámara |

En el laminador, establece la temperatura de cámara del perfil de filamento como de costumbre; los comandos `M141`/`M191` del G-code de inicio se gestionan automáticamente. Para ejemplos de macros de inicio, el orden de la cama y la cámara, y el problema del orden de comandos de OrcaSlicer, consulta [Uso del calentador de cámara](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Ventilador de filtración.** El ventilador tiene una salida simple de encendido y apagado (`output_pin dragonbreath_filter`); contrólalo con `SET_PIN PIN=dragonbreath_filter VALUE=1` (encender) y `VALUE=0` (apagar). Por seguridad, el dispositivo rechaza **encenderlo** mientras calienta o se enfría; siempre permite **apagarlo**.

**Funcionamiento del control.** No hay un modo automático o manual separado. Klipper envía la temperatura objetivo y mantiene una concesión mediante señales periódicas con el dispositivo; DragonBreath mantiene esa temperatura de forma autónoma en su propio controlador y **bloquea el calentador apagado si Klipper se detiene o falla** (mediante su vigilancia de comunicaciones). La cámara sigue las órdenes del laminador o las macros, y el dispositivo proporciona la protección de respaldo.

### Comando nativo {#native-command}

| Comando | Descripción |
|---------|-------------|
| `DRAGONBREATH_RESET` | Borrar un fallo bloqueado del dispositivo DragonBreath |

## Desactivación {#disabling}

Selecciona **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. Se elimina la configuración de Klipper y se reinicia Klipper. Esto no revierte el firmware del dispositivo; consulta [Migración desde Panda Breath](#migrating-from-panda-breath-no-usb) para saber cómo iniciar la placa con el firmware original.

## Diagnóstico {#troubleshooting}

**Klipper muestra un error del calentador o un fallo de `verify_heater`.** DragonBreath es un calentador lento que informa con una resolución de 1 °C; la configuración gestionada ya utiliza intervalos `verify_heater` más amplios. Si sigue fallando, comprueba la conexión Wi-Fi entre la impresora y el dispositivo.

**No se puede acceder al dispositivo.** Configura una reserva DHCP estática y usa la dirección IP en `dragonbreath.cfg`; mDNS puede no ser fiable.

**El calentador queda bloqueado apagado durante la impresión.** El dispositivo apaga el calentador si deja de recibir comunicación de Klipper (vigilancia de comunicaciones). Comprueba la estabilidad de Wi-Fi y después borra el fallo bloqueado con `DRAGONBREATH_RESET`.

**Acceso bloqueado o pérdida de red.** En el dispositivo, mantén pulsados **Power + Auto durante 5 s** para borrar la red y la configuración y volver al punto de acceso de configuración. El firmware no cambia y el calentador se desconecta.

**La impresión falla o la impresora se reinicia durante impresiones largas a alta temperatura.** Este es un síntoma de sobrecalentamiento de la placa base. Consulta [Sobrecalentamiento de la placa base](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Integra el [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) con su firmware **original**. Este firmware aplica ingeniería inversa a la API WebSocket de Panda Breath y presenta el dispositivo como un `heater_generic` estándar de Klipper, por lo que los comandos de temperatura de cámara del laminador (`M141`/`M191`) funcionan directamente.

> Si configuras un dispositivo nuevo o prefieres la opción mantenida, utiliza
> [DragonBreath](#dragonbreath).

## Requisitos previos {#prerequisites-1}

1. **Instala refrigeración para la placa base**; consulta [Riesgos y garantía](#risks-and-warranty).
2. Un dispositivo Panda Breath con firmware **v1.0.3 o v1.0.4**. (La v1.0.4 solo añade una
   interfaz MQTT opcional para Home Assistant; la vía de control WebSocket que utiliza esta integración no cambia, por lo que ambas versiones funcionan igual aquí).
3. **Reservas DHCP estáticas** para la impresora y el dispositivo Panda Breath en tu
   router. La IP de la impresora se incorpora al dispositivo Panda Breath durante la configuración y no debe cambiar al reiniciar. Klipper se conecta al Panda Breath por dirección IP en cada impresión.
4. Apaga y vuelve a encender el Panda Breath y espera al menos 5 segundos antes de activarlo.

## Activación {#enabling-1}

Actívalo desde la interfaz web de Firmware Config en **Integrations → PandaBreath / DragonBreath Chamber Heater → Panda Breath**.

Durante la configuración, la interfaz web solicitará la dirección IP de Panda Breath y vinculará automáticamente el dispositivo a la impresora.

El modo automático de Panda calienta la cámara hasta la temperatura objetivo bajo el control de Klipper y luego cede el mantenimiento y el enfriamiento al modo automático nativo de Panda (requiere firmware v1.0.3 o v1.0.4). También existe un **modo manual** antiguo basado exclusivamente en `heater_generic`, pero está oculto: es menos seguro si se pierde el dispositivo o la red durante la impresión y no se recomienda.

## Archivo de configuración {#configuration-file-1}

Al activarlo, se coloca un archivo de configuración en:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Para cambiar la dirección IP o el puerto, edita ese archivo directamente en Fluidd/Mainsail o mediante SSH:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Reinicia Klipper después de guardar.

## Uso {#usage-1}

Una vez activado, Panda Breath aparece como calentador de cámara en Fluidd/Mainsail. Usa comandos G-code estándar para controlarlo:

| Comando | Efecto |
|---------|--------|
| `M141 S45` | Establecer la temperatura objetivo de la cámara en 45 °C |
| `M191 S45` | Establecer la temperatura objetivo de la cámara en 45 °C y esperar hasta alcanzarla |
| `M141 S0` | Apagar el calentamiento de la cámara |

En el laminador, establece la temperatura de cámara del perfil de filamento como de costumbre; los comandos `M141`/`M191` del G-code de inicio se gestionan automáticamente.

### Calentar la cama y la cámara a la vez {#heating-the-bed-and-chamber-together}

Para usar la cama mientras se calienta la cámara, inicia primero la cama en el G-code de inicio de la máquina y después establece la temperatura objetivo de la cámara con `M141`, que no espera:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` es el marcador de OrcaSlicer para la temperatura de cámara. `M191` espera, por lo que nada posterior se ejecuta hasta que la cámara se calienta. Si tu G-code incluye un `M191` antes de estas líneas, lo añadió el laminador: desactiva la opción de control de temperatura de cámara en el perfil de filamento o la cama permanecerá apagada hasta que la cámara esté caliente.

### Esperar al enfriamiento {#waiting-for-cool-down}

Si la cámara está más caliente que la temperatura objetivo al comenzar una impresión, `M191` espera hasta que se enfríe. Para empezar inmediatamente, establece **Integrations → Panda Breath Cool-Down Wait** en **Disabled** en Firmware Config. El ajuste aparece cuando Panda Breath está activado. La espera para calentar la cámara no cambia.

Los materiales como PLA pueden ablandarse y obstruirse en una cámara caliente, por lo que debes mantener la espera activada si los imprimes después de una impresión con calefacción.

### Comandos nativos {#native-commands}

Hay comandos adicionales disponibles para controlar directamente el dispositivo:

| Comando | Parámetros | Descripción |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Activar o desactivar el modo automático nativo de Panda |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Iniciar el ciclo nativo de secado de filamento |
| `PANDA_BREATH_DRY_STOP` | — | Detener el ciclo de secado activo |

## Desactivación {#disabling-1}

Desactívalo mediante **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. El dispositivo se desvincula automáticamente de la impresora y se elimina el archivo de configuración.

## Diagnóstico {#troubleshooting-1}

**Klipper muestra un error del calentador o un fallo de verify_heater**

Panda Breath es un calentador externo lento que informa de la temperatura con una resolución de 1 °C. La configuración predeterminada de `verify_heater` usa intervalos ampliados de comprobación de ganancia y error para evitar falsos positivos. Si siguen apareciendo errores, comprueba la conexión WiFi entre la impresora y el dispositivo Panda Breath.

**No se puede acceder al dispositivo en `PandaBreath.local`**

La resolución mDNS puede no ser fiable. Configura una reserva DHCP estática y usa directamente la dirección IP en `panda_breath.cfg`.

**La impresión falla o la impresora se reinicia durante impresiones largas a alta temperatura**

Este es un síntoma de sobrecalentamiento de la placa base. Consulta [Sobrecalentamiento de la placa base](#motherboard-overheating) para ver soluciones de refrigeración.

---

## Documentación relacionada {#related-documentation}

- [Configuración del firmware](firmware_config.md): activa el calentador de cámara desde la interfaz web, en Integrations
- [Inclusiones personalizadas de Klipper y Moonraker](klipper_includes.md): personaliza aún más los archivos `dragonbreath.cfg` / `panda_breath.cfg` generados
- [DragonBreath](https://github.com/plastikman/DragonBreath): firmware del dispositivo, modelo de seguridad y configuración
- [Uso del calentador de cámara](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md): procedimientos de control y guía para el G-code de inicio del laminador
