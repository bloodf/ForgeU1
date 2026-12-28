---
title: "Plugins e ferramentas complementares"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugins e ferramentas complementares {#companion-plugins-and-tools}

Estes plugins e ferramentas de hardware de código aberto foram projetados para uso com **ForgeU1** e Snapmaker U1.

## Plugins do OrcaSlicer {#orcaslicer-plugins}

| Projeto | Finalidade | Integração com ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Plugin para OrcaSlicer 2.5+ para configurar impressões com mapeamento de cabeças, câmeras ao vivo, perfis de filamento RFID, sincronização Spoolman, gerenciador de arquivos e configurações de firmware | Lê `GET /firmware-config/api/capabilities` e usa as [APIs Wave 7](u1_apis.md) (autenticação `X-Api-Key`, Bearer, cookie ou `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Inventário Spoolman para OrcaSlicer com perfis de filamento sincronizados automaticamente e slots da impressora em tempo real | Funciona com [SpoolLink](spoolman.md) para que os perfis do fatiador correspondam aos carretéis carregados |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Calcula o preço de cada placa usando custo de filamento do Spoolman, energia, mão de obra, taxas, preços por lote e orçamentos | Lê dados de custo de filamento da mesma instância Spoolman usada pelo ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Cria cavidades para ímãs e NFC com pausas automáticas de impressão para OrcaSlicer 2.5+ | Funciona com `PAUSE`/`RESUME` do Klipper e a pausa segura na impressão por objeto do ForgeU1 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Organiza placas de impressão pela geometria real das peças para encaixar formas côncavas | Ferramenta de organização no fatiador compatível com trabalhos de impressão do ForgeU1 |

## Ferramentas complementares de hardware e computador {#companion-hardware-and-desktop-tools}

| Projeto | Finalidade | Integração com ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Balança de filamento ESP32-S3 de código aberto com NFC, inventário web local, Spoolman opcional e CAD imprimível | Acompanha o peso restante e as tags dos carretéis junto com [OpenRFID](design/rfid.md#enabling-openrfid) e [Spoolman](spoolman.md) do ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | Extensão Quick Look do macOS para arquivos de impressão 3D / CAD (STL, 3MF multicolorido, STEP, IGES, GLB, OBJ) e Markdown | Visualiza localmente no macOS placas exportadas da U1 e guias do repositório |

## Usar U1 Control com ForgeU1 {#using-u1-control-with-forgeu1}

1. Instale [U1 Control](https://github.com/bloodf/u1control) no OrcaSlicer 2.5+.
2. Configure-o com o endereço da impressora (`http://<printer-ip>`).
3. Se **Exigir login** (`force_logins: true`) estiver ativado no [Firmware Config](firmware_config.md), forneça sua chave de API do Moonraker (`X-Api-Key`) ou entre para que as verificações de autenticação nginx sejam aprovadas em `/firmware-config/`, `/screen/` e `/webcam*/`.
4. `u1control` chama `GET /firmware-config/api/capabilities` para detectar `brand: "ForgeU1"`, versão da camada ativa, câmeras, interface da tela, modo somente de visualização e endpoints disponíveis.

Consulte [APIs e contratos do ForgeU1](u1_apis.md) para a referência completa dos endpoints.
