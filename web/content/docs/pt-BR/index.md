---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Lançamento mais recente](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Pré-lançamento](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) é um firmware personalizado modular de código aberto para a impressora 3D Snapmaker U1 de 4 cabeças de impressão, baseado no `2.2.0.262` original. A documentação está disponível em [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 é um fork de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware), licenciado sob `GPL-3.0-or-later`. ForgeU1 é independente e não é afiliado à Snapmaker.

![Firmware Config Studio do ForgeU1](screenshots/firmware-config.png)

> **Aviso**: Embora a instalação de firmware personalizado não anule automaticamente a garantia do produto, qualquer dano causado ou atribuído à instalação ou ao uso de firmware personalizado não é coberto pela garantia. Use por sua conta e risco. Consulte os [termos de uso da Snapmaker](https://www.snapmaker.com/terms-of-use) para obter detalhes.
>
> O firmware personalizado destina-se a usuários com conhecimento técnico adequado. Entenda as implicações antes de continuar.

## Primeiros passos {#getting-started}

### Instalação {#installation}

Baixe o firmware dos [lançamentos do ForgeU1](https://github.com/bloodf/ForgeU1/releases). Leia as [notas de lançamento](https://github.com/bloodf/ForgeU1/releases/latest) e siga o [guia de instalação](install.md).

Abra **Ajuda e documentação** no [Firmware Config](firmware_config.md) para ler os guias em inglês offline. O site, o Firmware Config e o Gerenciador de filamentos oferecem suporte a 15 idiomas.

### Plugins complementares {#companion-plugins}

Combine o ForgeU1 com [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) e [PeekForge](https://github.com/bloodf/peekforge). Consulte [Plugins e ferramentas complementares](plugins.md).

### Compilar a partir do código-fonte {#building-from-source}

Consulte o [guia de compilação](development.md) para obter instruções sobre Docker. O site de documentação Next.js para Vercel usa `web/`.

## Comunidade {#community}

Entre no [Discord da Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) e visite o canal **#u1-printer** para conversar com outros usuários do ForgeU1, compartilhar experiências e obter ajuda.

## Recursos {#features}

**Web, APIs e configuração:**

- [Configuração de firmware](firmware_config.md) - Personalize o ForgeU1 pela interface web U1 Studio, pela documentação offline ou por `extended2.cfg`
- [APIs e contratos do ForgeU1](u1_apis.md) - Negociação de capacidades, APIs de RFID, câmera, saúde e IA, agendador de impressão, estabilização térmica, modo silencioso e verificações prévias
- [Atualizações modulares separadas](modular_updates.md) - Atualize camadas estendidas (~8–15 MB) e aplicativos independentes sem regravar a base `.bin`
- [Fluidd ou Mainsail](firmware_config.md#web) (selecionável) - Escolha sua interface web preferida com temas Snapmaker U1 Studio
- [Canais de atualização de firmware](firmware_upgrade.md) - Atualize diretamente dos lançamentos do ForgeU1 no GitHub com verificação SHA-256
- [Nome do host da impressora](hostname.md) - Defina o nome de host DHCP e DNS local a partir do nome da impressora ou de um valor personalizado
- [Plugins e ferramentas complementares](plugins.md) - Plugins do OrcaSlicer e ferramentas complementares de hardware e computador para ForgeU1

**Câmera e mídia:**

- [Suporte à câmera](camera_support.md) - Conjunto de câmera com aceleração de hardware e transmissão WebRTC para câmeras internas e USB
- [Tela remota](remote_screen.md) - Visualize e controle remotamente a tela da impressora, com modo opcional somente de visualização
- [Interface de tela sensível ao toque HelixScreen](helixscreen.md) - Substitua a interface original da tela sensível ao toque pela interface Klipper HelixScreen de terceiros
- [Traduções da tela sensível ao toque](touchscreen_translations.md) - Escolha polonês, italiano ou português, ou envie uma tradução personalizada
- [HTTPS](https.md) - Configure certificados de servidor e autenticação opcional de cliente
- [Syncthing](syncthing.md) - Sincronize pastas selecionadas com dispositivos confiáveis
- [Ask AI](assistant.md) - Verifique o estado da impressora e encontre guias locais com um modelo opcional do navegador
- Suporte a timelapse - Grave timelapses de impressão com limpeza automática
- [Ferramenta de recuperação de timelapse](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Recupere vídeos de timelapse que não podem ser reproduzidos

**Personalização do Klipper:**

- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md) - Adicione arquivos de configuração personalizados pelo Fluidd/Mainsail
- [Hooks de impressão do Klipper](klipper_hooks.md) - Reaja a `PRINT_START`, `PRINT_END` e `CANCEL_PRINT` sem modificar macros originais
- [Correção de esquadro](skew_correction.md) - Corrija uma estrutura XY fora de esquadro com `skew_correction` do Klipper e um hook de impressão
- [Ajustes do Klipper](tweaks.md) - [Otimizações experimentais dos drivers TMC](tweaks.md#tmc-autotune), [corrente reduzida](tweaks.md#tmc-reduced-current), [seleção de mesa aquecida](tweaks.md#heated-bed-type) e [processamento de objetos para malha adaptativa](tweaks.md#object-processing-for-adaptive-mesh)
- [Stub AFC-Lite](afc-lite.md) - Camada experimental de compatibilidade da interface AFC para Fluidd/Mainsail
- [Anycubic ACE via multiACE](multiace.md) - Suporte experimental ao Anycubic ACE no perfil de lançamento `extended-multiace`
- [Aquecedor de câmara Panda Breath](panda_breath.md) - Integração do aquecedor de câmara e filtro de ar BIQU Panda Breath de 300 W pelo Klipper `heater_generic`
- [Alimentadores de filamento](filament_feeders.md) - Seleção da configuração dos alimentadores, incluindo pré-carga de filamento mais longa para [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini) sem editar `filament_feed.py` ou `printer.cfg` manualmente
- [Desvio de cabeça de impressão com defeito](faulty_toolhead.md) - Desvio temporário para um termistor de cabeça de impressão com defeito para que as outras cabeças continuem utilizáveis
- [Trocar de cabeça durante a impressão](switch_print_extruder.md) - Passe manualmente uma impressão em andamento para outra cabeça com `SWITCH_PRINT_EXTRUDER`
- [Cabeça reserva](backup_toolhead.md) - Continue uma impressão em outra cabeça quando um carretel travar ou acabar
- [Suporte a tags RFID de filamento](design/rfid.md) - Suporte a NTAG213/215/216 para o [formato OpenSpool](design/openspool.md)
- [Detecção alternativa de filamento](design/rfid.md#enabling-openrfid) - Implementações alternativas de detecção com suporte estendido a carretéis e tags da Bambu, Creality, Anycubic e outras
- [Integração Spoolman](spoolman.md) - Sincronização automática de metadados de filamento e acompanhamento de carretéis pelo Spoolman, identificando carretéis por ID ou UID de cartão RFID, com [aplicativos complementares da comunidade](spoolman.md#apps) para identificar e vincular carretéis
- [Guia de configuração de tags NFC e Spoolman](nfc_spoolman_setup.md) - Guia passo a passo para identificar carretéis com tags e acompanhá-los no Spoolman

**Monitoramento e notificações:**

- [Monitoramento](monitoring.md) - Integração com Prometheus, Home Assistant, DataDog e outros sistemas de monitoramento
- [Notificações push](notifications.md) - Notificações de impressão, progresso e erro com imagens da câmera e códigos de erro por [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, e-mail ou webhook, configuradas no Firmware Config
- Notificações Apprise do Moonraker - Envie notificações de impressão para Discord, Telegram, Slack e mais de 90 serviços ([notificadores personalizados](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Acesso remoto:**

- [Acesso remoto por VPN](vpn.md) - Acesso remoto seguro pelo Tailscale
- [Acesso remoto pela nuvem](cloud.md) - Serviço de acesso remoto pela nuvem para impressoras 3D

## Suporte {#support}

Relate [problemas do ForgeU1](https://github.com/bloodf/ForgeU1/issues) no GitHub. Consulte [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) para ver os colaboradores do lançamento.
