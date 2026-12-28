---
title: "Plugins e ferramentas complementares"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugins e ferramentas complementares {#companion-plugins-and-tools}

Estes plugins e ferramentas de hardware de código aberto foram concebidos para utilização com o **ForgeU1** e a Snapmaker U1.

## Plugins OrcaSlicer {#orcaslicer-plugins}

| Projeto | Finalidade | Utilização com o ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Plugin OrcaSlicer 2.5+ para configuração de impressão com mapeamento de cabeças de impressão, câmaras em direto, perfis de filamento RFID, sincronização Spoolman, gestor de ficheiros e definições de firmware | Lê `GET /firmware-config/api/capabilities` e usa as [APIs Wave 7](u1_apis.md) (autenticação `X-Api-Key`, Bearer, cookie ou `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Inventário Spoolman para OrcaSlicer com perfis de filamento sincronizados automaticamente e posições da impressora em direto | Funciona com [SpoolLink](spoolman.md) para que os perfis do slicer correspondam às bobinas carregadas |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Calcula o preço de cada placa de impressão usando custos de filamento Spoolman, energia, mão de obra, taxas, preços por lote e orçamentos | Lê os dados de custo de filamento da mesma instância Spoolman usada pelo ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Cria cavidades para ímanes e NFC com pausas de impressão automáticas para OrcaSlicer 2.5+ | Funciona com `PAUSE`/`RESUME` do Klipper e a pausa segura na impressão por objeto do ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Organiza placas de impressão pela geometria real das peças para encaixar formas côncavas | Ferramenta de organização no slicer compatível com trabalhos de impressão ForgeU1 |

## Ferramentas complementares de hardware e ambiente de trabalho {#companion-hardware-and-desktop-tools}

| Projeto | Finalidade | Utilização com o ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Balança de filamento ESP32-S3 de código aberto com NFC, inventário Web local, Spoolman opcional e CAD imprimível | Acompanha o peso restante e as etiquetas das bobinas em conjunto com [OpenRFID](design/rfid.md#enabling-openrfid) e [Spoolman](spoolman.md) do ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Extensão Quick Look do macOS para ficheiros de impressão 3D / CAD (STL, 3MF multicolorido, STEP, IGES, GLB, OBJ) e Markdown | Pré-visualiza localmente no macOS placas U1 exportadas e guias do repositório |

## Utilizar U1 Control com ForgeU1 {#using-u1-control-with-forgeu1}

1. Instale [U1 Control](https://github.com/bloodf/u1control) no OrcaSlicer 2.5+.
2. Configure o endereço da impressora (`http://<printer-ip>`).
3. Se **Exigir início de sessão** (`force_logins: true`) estiver ativado no [Firmware Config](firmware_config.md), forneça a chave API do Moonraker (`X-Api-Key`) ou inicie sessão para passar as verificações de autenticação nginx em `/firmware-config/`, `/screen/` e `/webcam*/`.
4. `u1control` chama `GET /firmware-config/api/capabilities` para detetar `brand: "ForgeU1"`, a versão da camada ativa, câmaras, interface do ecrã, modo de apenas visualização e endpoints disponíveis.

Consulte [APIs e contratos ForgeU1](u1_apis.md) para a referência completa dos endpoints.
