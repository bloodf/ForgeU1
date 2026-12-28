---
title: "Preguntar a la IA"
---

# Preguntar a la IA {#ask-ai}

Ask AI es un panel experimental de diagnóstico de problemas para Snapmaker U1. Muestra una instantánea de solo lectura de la impresora y guías breves extraídas de la documentación de ForgeU1. Esas guías funcionan sin acceso a internet ni un modelo del navegador.

## Activar el panel {#enable-the-panel}

1. Abre **Firmware Config → Settings → Integrations**.
2. Activa **Ask AI (Experimental)** mientras la impresora está inactiva.
3. Vuelve a cargar Fluidd, Mainsail o Firmware Config y abre **Ask AI**.

El ajuste está desactivado de forma predeterminada. Desactívalo y vuelve a cargar las pestañas abiertas de la impresora para retirar el panel.

## Buscar ayuda local {#find-local-guidance}

Pregunta por una impresión en pausa, un error de cabezal, una transmisión de cámara, la primera capa o una etiqueta RFID. Elige **Find local guidance** para comprobar la impresora en la pestaña actual. Una pregunta vacía muestra una instantánea y puede sugerir una guía para una impresión pausada o fallida.

La instantánea incluye el estado de impresión, el cabezal activo y las temperaturas medidas y objetivo de los calentadores. Una lectura inferior al objetivo puede indicar un calentamiento normal. Compárala con la tendencia en directo del panel. En caso de error, anota el código completo mostrado en la pantalla de la impresora.

Las guías reconocen palabras clave en el idioma del panel y en inglés. En el estado `standby`, Klipper no indica una impresión activa. Puede haber una calibración en marcha.

Si Web Authentication está activado, inicia sesión antes de usar el panel. Si Moonraker o Klipper no pueden informar del estado, las guías locales siguen disponibles una vez cargado el panel.

## Preguntar al modelo del navegador {#ask-the-browser-model}

**Ask on-device AI** entrega la pregunta, la instantánea depurada y una guía local pertinente a la API `LanguageModel` integrada en el navegador. Cada pulsación autoriza una solicitud. El navegador debe ofrecer la API en una página segura y tener ya disponible el modelo. HTTP sin cifrar en una dirección LAN de la impresora aún permite usar las guías locales.

El asistente no inicia descargas. Si el navegador no tiene un modelo instalado, rechaza una solicitud o alcanza el límite de 20 segundos del modelo, usa las guías locales. Las respuestas del modelo pueden contener errores. Compáralas con la pantalla de la impresora y la guía de ForgeU1 indicada.

## Uso de datos y recursos {#data-and-resource-use}

Las preguntas están limitadas a 480 caracteres. El asistente lee una única consulta fija de estado de Moonraker por solicitud. Descarta los campos no reconocidos, incluidos nombres de archivo, registros y mensajes de estado de texto libre. No incluyas contraseñas ni otros secretos en las preguntas.

La impresora sirve recursos estáticos y transmite la solicitud de estado a través de su servidor web existente. La búsqueda de guías y la inferencia del modelo se ejecutan en tu navegador. El asistente no tiene cuenta de proveedor, clave API ni conexión a la nube. No almacena el historial de conversación y borra el panel al cerrarlo. No puede enviar comandos a la impresora ni cambiar ajustes.

La memoria usada por el modelo del navegador depende del dispositivo y navegador que utilices. El uso de memoria de la impresora con otros componentes opcionales aún no se ha medido.
