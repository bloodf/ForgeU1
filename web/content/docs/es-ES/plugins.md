---
title: "Complementos y herramientas asociados"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Complementos y herramientas asociados {#companion-plugins-and-tools}

Estos complementos y herramientas de hardware de código abierto están diseñados para combinarse con **ForgeU1** y Snapmaker U1.

## Complementos de OrcaSlicer {#orcaslicer-plugins}

| Proyecto | Función | Cómo se combina con ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Complemento de OrcaSlicer 2.5+ para preparar impresiones con asignación de cabezales, cámaras en directo, perfiles de filamento RFID, sincronización con Spoolman, gestor de archivos y ajustes de firmware | Lee `GET /firmware-config/api/capabilities` y usa las [API Wave 7](u1_apis.md) (autenticación `X-Api-Key`, Bearer, cookie o `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Inventario de Spoolman para OrcaSlicer con perfiles de filamento sincronizados automáticamente y ranuras de impresora en directo | Funciona junto con [SpoolLink](spoolman.md) para que los ajustes del laminador coincidan con las bobinas cargadas |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Calcula el precio de cada placa usando costes de filamento de Spoolman, energía, trabajo, tarifas, precios por lote y presupuestos | Lee datos de coste de filamento de la misma instancia Spoolman que usa ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Crea huecos para imanes y NFC con pausas automáticas de impresión para OrcaSlicer 2.5+ | Funciona con `PAUSE`/`RESUME` de Klipper y la pausa segura para impresión por objeto de ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Organiza placas según la geometría real de las piezas para encajar formas cóncavas | Herramienta de distribución del laminador compatible con trabajos de impresión de ForgeU1 |

## Herramientas asociadas de hardware y escritorio {#companion-hardware-and-desktop-tools}

| Proyecto | Función | Cómo se combina con ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Báscula de filamento ESP32-S3 de código abierto con NFC, inventario web local, Spoolman opcional y CAD imprimible | Registra el peso restante y las etiquetas de bobinas junto con [OpenRFID](design/rfid.md#enabling-openrfid) y [Spoolman](spoolman.md) de ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Extensión Vista Rápida de macOS para archivos de impresión 3D / CAD (STL, 3MF multicolor, STEP, IGES, GLB, OBJ) y Markdown | Previsualiza localmente en macOS placas U1 exportadas y guías del repositorio |

## Usar U1 Control con ForgeU1 {#using-u1-control-with-forgeu1}

1. Instala [U1 Control](https://github.com/bloodf/u1control) en OrcaSlicer 2.5+.
2. Configúralo con la dirección de tu impresora (`http://<printer-ip>`).
3. Si **Exigir inicio de sesión** (`force_logins: true`) está activado en [Firmware Config](firmware_config.md), proporciona tu clave API de Moonraker (`X-Api-Key`) o inicia sesión para que las comprobaciones de autenticación de nginx pasen en `/firmware-config/`, `/screen/` y `/webcam*/`.
4. `u1control` llama a `GET /firmware-config/api/capabilities` para detectar `brand: "ForgeU1"`, la versión de capa activa, cámaras, interfaz de pantalla, modo de solo visualización y puntos disponibles.

Consulta [API y contratos de ForgeU1](u1_apis.md) para la referencia completa de puntos de acceso.
