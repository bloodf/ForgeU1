---
title: "Ajustes de Klipper"
---

# Ajustes de Klipper {#klipper-tweaks}

Ajustes experimentales avanzados para la configuración de Klipper y funciones de la impresora. Estos ajustes se configuran mediante la interfaz web de [Configuración de firmware](firmware_config.md). **Tipo de cama caliente** está en **Ajustes → Componentes Snapmaker**, **Pausa segura para impresión por objeto** y **Procesamiento de objetos para malla adaptativa** están en **Ajustes → Preferencias de impresión**, y los demás ajustes de esta página están en **Ajustes → Ajustes**. Los ajustes que reinician Klipper se bloquean mientras hay una impresión activa.

> **Advertencia**: Son funciones experimentales que pueden modificar ajustes de bajo nivel de la impresora. Úsalas con precaución y supervisa cuidadosamente la impresora después de activarlas.

## Placas base con el chip `gd32h757` {#mainboards-with-the-gd32h757-chip}

Algunas impresoras tienen una placa base con el chip `gd32h757`. Cargan `printer_v2.cfg` en lugar de `printer.cfg` y controlan los motores X, Y y Z sin controladores TMC. Para comprobarlo, busca `Main MCU model:` en el registro del sistema.

En estas placas base se ocultan **TMC AutoTune**, **Corriente reducida de TMC**, **Refuerzo del ventilador de controladores** y **Velocidad máxima**, porque están hechos para la placa base TMC. También se oculta AFC-Klipper-Add-On completo. Los demás ajustes y tus archivos en `extended/klipper/` funcionan como siempre.

Los archivos de `extended/klipper/` no deben usar `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` ni `[tmc2209 stepper_z]` o Klipper no arrancará. Si `tmc_autotune.cfg`, `tmc_current.cfg` o `10_max_speed.cfg` está presente desde antes, elimínalo.

Consulta [Versiones de impresora](design/printer_versions.md) para más detalles.

## TMC AutoTune {#tmc-autotune}

Ajusta los registros de chopper SpreadCycle y retardo para los controladores de motores X e Y TMC2240.

El firmware original `2.2.0` ejecuta los controladores X e Y TMC2240 en modo SpreadCycle (los umbrales StealthChop y CoolStep no están activados) y aplica `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` y `SLOPE_CONTROL=2` mediante `SET_TMC_FIELDS` después del homing. Como los registros StealthChop (`driver_PWM_*`) y CoolStep (`driver_SE*`) no tienen efecto en el modo SpreadCycle original, `tmc_autotune.cfg` los omite y conserva solo los parámetros SpreadCycle activos (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` y `driver_IRUNDELAY`).

**Qué hace:**
- Aumenta `driver_HEND` del valor original `8` a `9` en `stepper_x` y `stepper_y` (también lo recoge la macro `SET_TMC_FIELDS` posterior al homing)
- Establece `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` y `driver_IRUNDELAY: 0`
- Conserva los valores originales `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` y `driver_TPFD: 2`

**Riesgos:**
- Puede cambiar la resonancia de los motores o hacer que se calienten más
- Puede reducir el par o causar pérdida de pasos bajo cargas elevadas
- Cambia parámetros de controlador de bajo nivel que sustituyen los valores originales

**Recomendación:**
- Vuelve a ejecutar la calibración de compensación de vibraciones del motor (input shaper / `SHAPER_CALIBRATE`) después de activar o desactivar este ajuste
- Supervisa las temperaturas de los motores durante el primer uso
- Prueba con impresiones sencillas antes de trabajos de producción
- Vuelve a desactivarlo si experimentas problemas

**Configuración:** Configura en **Ajustes → Ajustes → TMC AutoTune** en la interfaz web de Configuración de firmware. Se bloquea mientras hay una impresión activa.

## Refuerzo del ventilador de controladores {#driver-fan-boost}

**Ajustes → Ajustes → Refuerzo del ventilador de controladores** está desactivado por defecto. En placas base TMC2240, permite que las temperaturas de los controladores X e Y aumenten la velocidad del ventilador de alimentación. El controlador más caliente establece un mínimo del 40 % a 55 °C que aumenta hasta el 100 % a 75 °C. El mínimo deja de aplicarse por debajo de 52 °C o cuando no están disponibles ambas temperaturas de controlador. Las reglas originales de boquilla aún pueden solicitar una velocidad mayor.

Ejecuta `DRIVER_FAN_STATUS` en la consola de Klipper para ver ambas temperaturas, el refuerzo y la velocidad del ventilador de alimentación. El ventilador puede hacer más ruido mientras los controladores estén calientes.

## Corriente reducida de TMC {#tmc-reduced-current}

Reduce la corriente de funcionamiento de motores de 1.2A a 1.0A para los ejes X e Y.

**Qué hace:**
- Reduce la corriente de los motores de los ejes X e Y a 1.0A
- Reduce el calor generado por los motores
- Reduce el ruido de funcionamiento de los motores

**Riesgos:**
- Puede causar pérdida de pasos con cargas elevadas o movimientos rápidos
- Puede causar desplazamientos de capa en impresiones exigentes
- Puede reducir la precisión de posicionamiento con aceleraciones elevadas

**Recomendación:**
- Vuelve a ejecutar la calibración de compensación de vibraciones del motor (input shaper / `SHAPER_CALIBRATE`) después de activar o desactivar este ajuste
- Supervisa la calidad de impresión después de activarlo
- Vigila los desplazamientos de capa o problemas de posicionamiento
- Desactívalo si experimentas problemas de movimiento

**Configuración:** Configura en **Ajustes → Ajustes → Corriente reducida de TMC** en la interfaz web de Configuración de firmware. Se bloquea mientras hay una impresión activa.

## Velocidad máxima {#max-speed}

Aumenta los límites de movimiento XY y acelera los cambios de herramienta. Solo cambia ajustes de movimiento: no modifica registros de controladores, por lo que el homing sin sensores no se ve afectado.

Ambos niveles hacen funcionar la impresora por encima de los límites de movimiento establecidos por Snapmaker: la columna `Stock` de abajo es la configuración nominal y todos los valores a su derecha superan las especificaciones de la máquina. La comunidad ha probado estos valores, pero el fabricante no los ha validado, y la velocidad adicional aumenta el desgaste.

Valores derivados de [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Dos niveles:**

| | Original | Equilibrada | Agresiva |
|---|---|---|---|
| Velocidad XY máxima | 500 mm/s | 600 mm/s | 750 mm/s |
| Aceleración máxima | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Velocidad de cambio de herramienta | 400 mm/s | 550 mm/s | 700 mm/s |
| Velocidad lenta de entrada en estación | 60 mm/s | 40 mm/s | 60 mm/s |
| Velocidad de captura en estación | 10 mm/s | 30 mm/s | 50 mm/s |
| Aceleración de cambio de herramienta | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Cuál elegir:** comienza con `Balanced` y pasa a `Aggressive` solo cuando los cambios de herramienta sean fiables. La velocidad de entrada en estación de `Balanced` está deliberadamente por debajo de la original: ese movimiento es corto, por lo que una aproximación ligeramente más lenta es esperada y no una regresión.

**Requisitos:**
- Las posiciones de las estaciones están correctamente calibradas
- La tensión de las correas es correcta
- Input shaper está calibrado para tu impresora (ejecuta `SHAPER_CALIBRATE`)
- Los cambios de herramienta ya son fiables con la configuración original

**Riesgos:**
- Mayor desgaste al hacer funcionar la impresora por encima de sus límites nominales
- Choques contra las estaciones de herramientas si sus posiciones son incorrectas
- Desplazamientos de capa y pérdida de pasos con cargas elevadas
- Temperaturas más altas en controladores y motores
- Resonancias y otros defectos de calidad si input shaper no está calibrado

**Recomendación:**
- Calibra completamente la impresora antes de activarlo
- Comienza con `Balanced` y una impresión de prueba pequeña, y observa los primeros cambios de herramienta
- Desactívalo si observas problemas de alineación de estaciones o desplazamientos de capa

**Nota:** Este ajuste no se puede combinar con [Corriente reducida de TMC](#tmc-reduced-current): no se ha probado el funcionamiento de los motores X/Y a 1.0A con estos límites de velocidad aumentados. Firmware Config rechaza esa combinación e indica qué ajuste desactivar primero. [TMC AutoTune](#tmc-autotune) puede usarse junto con Velocidad máxima; ambos ya no cambian ningún ajuste en común.

**Configuración:** Esta función **solo** se puede configurar mediante la interfaz web Configuración de firmware. La configuración manual no es compatible.

## Tipo de cama caliente {#heated-bed-type}

Selecciona la configuración de la cama caliente instalada. El valor predeterminado es `Stock`; selecciona `R3men Graphite Bed` solo si esa cama está instalada.

**Qué hace:**
- Aplica la definición de termistor y los ajustes del calentador de cama R3men, incluida una temperatura máxima de 120°C
- Establece el final de carrera y la posición máxima del eje Z en 265 mm y limita los movimientos de aparcamiento a 260.5 mm
- Reinicia Klipper después de cambiar la selección

**Nota sobre el termistor:** Tanto la cama original como la R3men utilizan un termistor NTC estándar de 100K. La configuración R3men usa un valor beta diferente (`4157.62`) para introducir un desplazamiento intencionado en la medición de temperatura, por lo que la cama funciona más caliente que la temperatura mostrada. R3men añadió este desplazamiento para ayudar a que las esquinas de la cama alcancen la temperatura objetivo y publica el valor en sus [instrucciones de instalación](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Calculado frente a la tabla del sensor original:

| Mostrada | Real |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C (límite) | 123.9°C |

R3men especifica la cama para hasta 130°C. Seleccionar la configuración R3men es opcional, pero selecciona `sensor_type: R3men_bed`, que requiere la definición de termistor R3men. La opción R3men también cambia los ajustes de calentador y eje Z descritos arriba.

Para prescindir del desplazamiento del valor beta manteniendo los demás ajustes R3men:
1. Selecciona `R3men Graphite Bed` en Configuración de firmware
2. Abre `extended/klipper/r3men_bed.cfg` en Fluidd o Mainsail
3. Sustituye `sensor_type: R3men_bed` por `sensor_type: Generic 3950`
4. Guarda el archivo y reinicia Klipper

`Generic 3950` es un tipo de termistor integrado de Klipper y no requiere una definición personalizada. Configuración de firmware no puede seleccionar el termistor por separado: al seleccionar `R3men Graphite Bed` de nuevo se sobrescribe el archivo y se restaura `sensor_type: R3men_bed`, así que repite la edición si es necesario.

**Riesgos:**
- Seleccionar la configuración R3men para una cama distinta cambia los ajustes de calentador y eje Z para un hardware incorrecto
- Los ajustes incorrectos de calentador o eje Z pueden causar calentamiento o movimiento inseguros

**Recomendación:**
- Establece **Printable height** en 260.5 mm en los ajustes de impresora del laminador. La cama R3men es más gruesa y deja menos recorrido Z
- Confirma que la cama caliente de grafito R3men está instalada antes de seleccionarla
- Supervisa cuidadosamente la impresora al calentar la cama y mover el eje Z por primera vez
- Al volver a instalar la cama original, selecciona `Stock` antes de calentar o hacer homing. Hasta entonces permanecen activos el límite de 120°C, el desplazamiento de temperatura y la altura Z de 265 mm

**Configuración:** Selecciona la cama instalada en **Ajustes → Componentes Snapmaker → Tipo de cama caliente** en la interfaz web de Configuración de firmware. Confirma la advertencia. Klipper se reinicia para aplicar la selección.

## Pausa segura para impresión por objeto {#print-by-object-safe-pause}

Evita que el cabezal choque con objetos terminados más altos al pausar o reanudar un trabajo de impresión por objeto.

**Qué hace:**
- Restablece `INNER_PAUSE.max_printed_z` a `0.0` en `PRINT_START`
- Actualiza `max_printed_z` de forma monótona en `SET_PRINT_STATS_INFO` siempre que la Z actual supere el valor guardado, para que los laminadores que restablecen `CURRENT_LAYER` por objeto no borren la altura registrada
- Al pausar, baja la cama la mayor distancia entre los 5 mm originales y la necesaria para salvar `max_printed_z` más la separación configurada (`2.0` mm predeterminados o `5.0` mm), limitada a `move_z_max_heigh`
- Al reanudar, pasa `XY_FIRST=1` a `RESUME_BASE` para que el cabezal se mueva horizontalmente sobre el objeto activo antes de elevar la cama
- Al establecerse en `Disabled`, omite tanto la separación Z adicional en `INNER_PAUSE` como `XY_FIRST=1` en `INNER_RESUME` para restaurar el comportamiento original de pausa y reanudación

**Opciones:**
- `Enabled — 2 mm clearance` (predeterminado): deja 2 mm de separación sobre el objeto impreso más alto
- `Enabled — 5 mm clearance`: deja 5 mm de separación sobre el objeto impreso más alto
- `Disabled`: usa la bajada de pausa original y el movimiento diagonal de reanudación

**Configuración:** Configura en **Ajustes → Preferencias de impresión → Pausa segura para impresión por objeto** en la interfaz web de Configuración de firmware. Se bloquea mientras hay una impresión activa.

## Hooks del ciclo de vida de Klipper {#klipper-lifecycle-hooks}

Ejecuta hooks `gcode_macro` personalizados registrados con los prefijos `_PRINT_START_`, `_PRINT_END_` y `_CANCEL_PRINT_` mediante el módulo adicional de Klipper `print_hooks` (`RUN_PRINT_HOOKS`). Consulta [Hooks de impresión de Klipper](klipper_hooks.md) para ejemplos de macros.

**Qué hace:**
- Ejecuta los hooks coincidentes en orden alfabético por nombre de macro
- Aísla cada hook en su propio gestor de errores: si falla uno, el error se registra y muestra en la consola mientras continúan los demás hooks y la macro que lo llamó
- Ejecuta hooks `_CANCEL_PRINT_` después de `TURN_OFF_HEATERS` en `CANCEL_PRINT` para apagar los calentadores antes de ejecutar cualquier hook de cancelación
- Protege las llamadas a hooks en `fluidd.cfg` con `{% if 'print_hooks' in printer %}` para que la falta de configuración nunca genere un error de comando desconocido

**Opciones:**
- `Enabled (Error-Isolated)` (predeterminado): establece `enabled: True` en `extended/klipper/01_print_hooks.cfg`
- `Disabled`: establece `enabled: False` en `extended/klipper/01_print_hooks.cfg` para omitir todos los hooks del ciclo de vida

**Configuración:** Configura en **Ajustes → Ajustes → Hooks del ciclo de vida de Klipper** en la interfaz web de Configuración de firmware. Se bloquea mientras hay una impresión activa.

## Procesamiento de objetos para malla adaptativa {#object-processing-for-adaptive-mesh}

Activa el procesamiento de objetos en el gestor de archivos de Moonraker para admitir funciones de malla adaptativa.

**Qué hace:**
- Procesa archivos gcode para extraer información de objetos
- Genera límites para la nivelación de malla adaptativa
- Permite ajustes y controles de impresión por objeto

**Riesgos:**
- Puede causar tiempos de procesamiento muy largos para archivos gcode grandes (> 100MB)
- Puede causar demoras prolongadas al subir archivos
- Snapmaker Orca puede permanecer en el 100 % durante mucho tiempo al enviar impresiones
- Alto uso de memoria durante el procesamiento de archivos
- Puede demorar el inicio de las impresiones

**Importante:**
- Activar este ajuste por sí solo no es suficiente para usar la malla adaptativa
- También debes actualizar el gcode de inicio del laminador para usar: `BED_MESH_CALIBRATE ADAPTIVE=1`
- Esto indica a Klipper que genere la malla solo en el área donde se imprimirán objetos

**Recomendación:**
- **Método preferido:** Activa `Exclude Object` en los ajustes del laminador en lugar de esta opción
- Las etiquetas de objetos generadas por el laminador son más fiables y no requieren procesamiento en el servidor
- Activa el procesamiento de objetos de Moonraker solo si tu laminador no admite la exclusión de objetos
- Desactívalo si imprimes archivos gcode grandes con frecuencia
- Supervisa los tiempos de subida de archivos después de activarlo
- Considera dividir modelos grandes en impresiones más pequeñas si el procesamiento es demasiado lento

**Configuración:** Esta función **solo** se puede configurar mediante la interfaz web Configuración de firmware. La configuración manual no es compatible.

## Forzar nivelación automática de cama {#force-auto-bed-leveling}

Sustituye la preferencia de calibración de malla de cama de la impresora para que cada impresión ejecute una malla antes de comenzar.

- **Forzar malla completa**: ejecuta una malla completa de cama antes de cada impresión (`extended/klipper/bed_leveling_force.cfg`).
- **Forzar malla adaptativa**: sondea solo el área cubierta por los objetos impresos (`extended/klipper/bed_leveling_adaptive_force.cfg`). La malla adaptativa requiere activar **Exclude Object** en el laminador para que Klipper reciba los límites de los objetos; de lo contrario recurre a una malla completa.
- **Desactivado** (predeterminado): sigue la preferencia de impresión normal de Snapmaker.

Configura en **Ajustes → Preferencias de impresión → Forzar calibración de malla de cama**. Se bloquea mientras hay una impresión activa.

## Forzar timelapse {#force-timelapse}

Permite que `TIMELAPSE_START` omita la preferencia de timelapse de Snapmaker y grabe un timelapse siempre que el laminador invoque las macros de timelapse (`extended/klipper/timelapse_force.cfg`).

Si el laminador ofrece ambos métodos, el tradicional captura una imagen en cada cambio de capa. El suave aparca antes el cabezal. Forzar la grabación no elige el método ni añade las macros que faltan.

El G-code del laminador debe llamar a `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` y `TIMELAPSE_STOP`.

Configura en **Ajustes → Preferencias de impresión → Forzar timelapse** (`disabled` por defecto). Se bloquea mientras hay una impresión activa.

## Calibración inteligente de flujo {#smart-flow-calibration}

Omite la calibración de flujo previa a la impresión para cabezales cuyo filamento cargado no se ha descargado, retirado, editado ni reasignado desde su última calibración de flujo satisfactoria.

**Qué hace:**
- Registra el estado del canal y la firma del filamento (incluido `filament_spool_id` cuando está definido en `print_task_config`, para que las asignaciones directas de SpoolLink invaliden el canal)
- Ejecuta la validación del canal tanto desde `_PRINT_START_SMART_FLOW` como dentro de los envoltorios de calibración y precalentamiento para que funcione incluso cuando los hooks del ciclo de vida de Klipper están desactivados
- Solo registra una vía como válida cuando la calibración de flujo tiene éxito (`SUCCESS=1` de `flow_calibrator.py`), lo que evita guardar valores predeterminados de reserva en la caché
- Utiliza un enlace simbólico `smart_flow_save_variables.cfg` independiente gestionado por `klipper.d/20-smart-flow-vars.sh`, que omite añadir `[save_variables]` cuando otra configuración activa (por ejemplo, `multiACE`) ya lo define
- Proporciona las macros `SMART_FLOW_RESET` y `SMART_FLOW_MARK_VALID`, cada una con un parámetro opcional `EXTRUDER=0..3`

**Configuración:** Configura esta función en **Settings → Print Preferences → Smart Flow Calibration** (`disabled` de forma predeterminada). Se bloquea mientras hay una impresión activa.

## Enfriamiento rápido de la boquilla {#fast-nozzle-cooldown}

Asistencia experimental del ventilador de capa para el enfriamiento final de la boquilla antes del posicionamiento preciso de Z. Actívala en **Settings → Print Preferences → Fast Nozzle Cooldown**. Está desactivada de forma predeterminada y no puede cambiarse durante una impresión.

En el G-code de inicio del laminador, busca el último `M109` de la boquilla activa después de `FINELY_CLEAN_NOZZLE_STAGE_2` y antes del `G28 Z` preciso. Sustituye solo esa espera por `FAST_NOZZLE_COOLDOWN S=<temperature>` y conserva la temperatura objetivo del laminador. Por ejemplo, sustituye `M109 S130` por `FAST_NOZZLE_COOLDOWN S=130`. Conserva ambas etapas de limpieza de la boquilla, los comandos del ventilador auxiliar y todos los pasos de posicionamiento y sondeo.

El comando ejecuta la espera original `M109` a la misma temperatura. Si el ajuste está activado, también pone en marcha el ventilador de capa durante el enfriamiento y restablece su velocidad anterior aproximadamente 5 °C por encima de la temperatura objetivo. La opción de configuración `settle_margin` de `[fast_nozzle_cooldown]` establece ese margen en °C. Deja los demás comandos `M109`, incluidas las esperas de cambio de herramienta y calibración de flujo.

## Controles del ventilador de extracción {#exhaust-fan-controls}

Añade controles opcionales de bloqueo manual y caudal mínimo para el ventilador de extracción del purificador durante los modos de retención de calor de la cámara.

**Qué hace:**
- **Bloqueo manual del ventilador de extracción**: mientras un modo de cámara está activo, un comando manual de velocidad en `exhaust_fan` (incluido `0%`) o mediante `control/purifier` permanece vigente hasta que el modo vuelve a inactivo, se detiene la impresión o ejecutas `SET_PURIFIER EXHAUST_LOCK=0`. Si la cámara alcanza la temperatura crítica, el ventilador sigue aumentando hasta la velocidad máxima y la alarma de temperatura crítica pausa la impresión
- **Velocidad mínima del ventilador de extracción**: mantiene el ventilador de extracción en `10%`, `20%` o `30%` en lugar de `0%` en los modos de precalentamiento y cámara caliente cuando el bloqueo manual no está activo

**Configuración:** Configura estas opciones en **Settings → Print Preferences → Exhaust Fan Manual Lock** y **Exhaust Fan Minimum Speed** (`disabled` y `0%` de forma predeterminada). Se bloquean mientras hay una impresión activa.

## Pasos al iniciar la impresión {#print-start-steps}

Los perfiles de la U1 en OrcaSlicer llaman a tres comandos del firmware original al iniciar una impresión. Actúan sobre los cabezales que usa la impresión. La impresora los lee del archivo, así que los comandos funcionan igual si inicias la impresión desde OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca o la pantalla táctil.

| Comando | Qué hace |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Recoge cada cabezal una vez, unos 5 segundos por cada uno |
| `SM_PRINT_AUTO_FEED` | Carga el filamento que está en el alimentador pero no en el cabezal |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Purga 20 mm de filamento en el primer uso de un cabezal, unos 15 segundos por cada uno |

El perfil mixto `0.4+0.6 nozzle` de OrcaSlicer no tiene estos comandos. Para usarlos, copia el G-code de inicio y de cambio de filamento del perfil de 0.4 mm.

Cada comando tiene un ajuste en **Settings → Print Preferences**, activado de forma predeterminada. Se bloquean mientras hay una impresión activa.

| Ajuste | Desactivado |
|---|---|
| Toolhead Check at Print Start | Un cabezal que no se puede recoger se detecta en su primer uso durante la impresión |
| Load Filament at Print Start | La impresión se pausa en el primer uso de un cabezal sin filamento cargado. Al reanudar tras acabarse el filamento, la bobina nueva se sigue cargando |
| Purge at First Use | Las primeras líneas de cada cabezal pueden salir finas |

Con la purga desactivada, la boquilla tampoco se calienta a la temperatura de impresión ni se vuelve a enfriar para purgar antes de la impresión, lo que tarda aproximadamente un minuto. Un G-code de inicio que extruye antes del primer `G28 Z` no cambia.

## Sensor de temperatura de la placa base {#mainboard-temperature-sensor}

Añade una entrada `[temperature_sensor Mainboard]` que utiliza el sensor `temperature_host` de Klipper para mostrar la temperatura del procesador principal en el panel.

- Límites: de `0` a `100` °C (Klipper se apaga por encima de `100` °C)
- Configúralo en **Settings → Tweaks → Mainboard Temperature Sensor** (`disabled` de forma predeterminada). Se bloquea mientras hay una impresión activa.

## Aceleración Z {#z-acceleration}

Cambia `[printer] max_z_accel` del valor original de `500` mm/s² a `300`, `200` o `100` mm/s² para que los saltos de Z sean más silenciosos.

- Configúralo en **Settings → Tweaks → Z Acceleration** (`stock` de forma predeterminada). Se bloquea mientras hay una impresión activa.

## Tiempo de inactividad {#idle-timeout}

Cambia `[idle_timeout] timeout` del valor original de `5` minutos (`300` s) a `10`, `20`, `30` o `60` minutos (`600`, `1200`, `1800` o `3600` s).

- Configúralo en **Settings → Tweaks → Idle Timeout** (`stock` de forma predeterminada). Se bloquea mientras hay una impresión activa.

## Resolución de arco {#arc-resolution}

Cambia `[gcode_arcs] resolution` del valor original de `0.5` mm a `0.1` mm para segmentar los arcos con mayor precisión (usa algo más de CPU del equipo anfitrión en movimientos con arcos densos).

- Configúralo en **Settings → Tweaks → Arc Resolution** (`stock` de forma predeterminada). Se bloquea mientras hay una impresión activa.

## Gráficos de Input Shaper {#input-shaper-graphs}

Activa `[resonance_tester] debug: 1` para que `SHAPER_CALIBRATE` y `TEST_RESONANCES` escriban resúmenes CSV del modelador, además de gráficos PNG si `matplotlib` está instalado en Python.

- Al activar el interruptor se comprueba si `python3` dispone de `matplotlib` y se indica si la salida PNG está disponible
- Incluye el parche de Klipper `14_resonance_tester_debug_shapers.patch` para que `debug: 1` ya no provoque un apagado por `TypeError` durante `TEST_RESONANCES`
- Configúralo en **Settings → Tweaks → Input Shaper Graphs** (`disabled` de forma predeterminada). Se bloquea mientras hay una impresión activa.

## Cómo configurar {#how-to-configure}

1. Abre la interfaz web de la impresora (Fluidd o Mainsail)
2. Ve a **Firmware Config** en el menú
3. Ve a **Settings → Tweaks**
4. Selecciona la opción deseada para cada ajuste
5. Confirma el cuadro de advertencia si aparece
6. Klipper se reiniciará automáticamente para aplicar los cambios

Los cambios surten efecto inmediatamente después de reiniciar Klipper, sin reiniciar la impresora.

## Detalles técnicos {#technical-details}

Estos ajustes funcionan añadiendo, actualizando o eliminando archivos de configuración en `/oem/printer_data/config/extended/`:
- `klipper/01_print_hooks.cfg` - Los ganchos del ciclo de vida de Klipper activan o desactivan el ajuste (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - Enlace simbólico de sustitución de pausa segura de impresión por objeto (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, ausente para el valor predeterminado de 2 mm)
- `klipper/smart_flow_calibration.cfg` y `klipper/smart_flow_save_variables.cfg` - Macros de calibración inteligente de flujo y enlace simbólico `[save_variables]` protegido
- `klipper/fast_nozzle_cooldown.cfg` - activa la asistencia del ventilador para `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` y `klipper/purifier_exhaust_min_*.cfg` - Sustituciones del bloqueo y la velocidad mínima del ventilador de extracción
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - Ajustes opcionales de Klipper
- `klipper/tmc_autotune.cfg` - Parámetros de SpreadCycle de TMC AutoTune
- `klipper/tmc_current.cfg` - Ajustes de corriente reducida
- `klipper/10_max_speed.cfg` - Límites de movimiento y velocidades de cambio de herramienta de Max Speed (ambos niveles se instalan en este mismo archivo)
- `klipper/r3men_bed.cfg` - Ajustes del calentador de cama de grafito R3men y del eje Z
- `moonraker/object_processing.cfg` - Ajustes de procesamiento de objetos de Moonraker
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - pasos de inicio de impresión desactivados

Estos archivos se incluyen automáticamente en la configuración principal de la impresora si existen. La interfaz Firmware Configuration puede sobrescribir los cambios manuales.

La definición del termistor R3men se proporciona por separado con el firmware y se incluye en la configuración de Klipper.
