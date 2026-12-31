---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Lançamento mais recente](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Pré-lançamento](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) é firmware personalizado modular de código aberto para a impressora 3D Snapmaker U1 de 4 cabeças de impressão, baseado no `2.2.0.262` original. A documentação está disponível em [forgeu1.vercel.app](https://forgeu1.vercel.app).

O ForgeU1 é um fork de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) licenciado sob `GPL-3.0-or-later`. O ForgeU1 é independente e não está afiliado à Snapmaker.

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **Aviso**: Embora a instalação de firmware personalizado não invalide automaticamente a garantia do produto, quaisquer danos causados pela instalação ou utilização de firmware personalizado, ou a elas atribuíveis, não estão cobertos pela garantia. Utilize por sua conta e risco. Consulte os [Termos de utilização da Snapmaker](https://www.snapmaker.com/terms-of-use) para obter detalhes.
>
> O firmware personalizado destina-se a utilizadores com conhecimentos técnicos adequados. Certifique-se de que compreende as implicações antes de prosseguir.

## Primeiros passos {#getting-started}

### Instalação {#installation}

Transfira o firmware a partir dos [lançamentos ForgeU1](https://github.com/bloodf/ForgeU1/releases). Leia as [notas de lançamento](https://github.com/bloodf/ForgeU1/releases/latest) e siga o [guia de instalação](install.md).

Abra **Help & Docs** no [Firmware Config](firmware_config.md) para ler os guias em inglês sem ligação à internet. O site, o Firmware Config e o Filament Manager suportam 15 idiomas.

### Plugins complementares {#companion-plugins}

Combine o ForgeU1 com [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) e [PeekForge](https://github.com/bloodf/peekforge). Consulte [Plugins e ferramentas complementares](plugins.md).

### Compilação a partir do código-fonte {#building-from-source}

Consulte o [guia de compilação](development.md) para obter instruções sobre Docker. O site de documentação Next.js para Vercel usa `web/`.

## Comunidade {#community}

Entre no [Discord da Snapmaker](https://discord.com/invite/snapmaker-official-1086575708903571536) e visite o canal **#u1-printer** para contactar outros utilizadores do ForgeU1, partilhar experiências e obter ajuda.

## Funcionalidades {#features}

**Web, APIs e configuração:**

- [Configuração do firmware](firmware_config.md) - Personalize o ForgeU1 através da interface Web U1 Studio, documentação offline ou `extended2.cfg`
- [APIs e contratos ForgeU1](u1_apis.md) - Negociação de capacidades, APIs de RFID/câmara/estado/IA, agendador de impressão, estabilização térmica, modo silencioso e verificações prévias
- [Atualizações modulares divididas](modular_updates.md) - Atualize camadas alargadas (~8–15 MB) e aplicações autónomas sem reinstalar a base `.bin`
- [Fluidd ou Mainsail](firmware_config.md#web) (selecionável) - Escolha a interface Web preferida com temas Snapmaker U1 Studio
- [Canais de atualização de firmware](firmware_upgrade.md) - Atualize diretamente a partir dos lançamentos ForgeU1 no GitHub com verificação SHA-256
- [Nome de anfitrião da impressora](hostname.md) - Defina o nome de anfitrião DHCP e DNS local a partir do nome da impressora ou de um valor personalizado
- [Plugins e ferramentas complementares](plugins.md) - Plugins OrcaSlicer e ferramentas de hardware e ambiente de trabalho para ForgeU1

**Câmara e multimédia:**

- [Suporte de câmara](camera_support.md) - Sistema de câmara com aceleração por hardware e transmissão WebRTC para câmaras internas e USB
- [Ecrã remoto](remote_screen.md) - Veja e controle o ecrã da impressora remotamente, com modo opcional de apenas visualização
- [Interface de ecrã tátil HelixScreen](helixscreen.md) - Substitua a interface original do ecrã tátil pela interface Klipper de terceiros HelixScreen
- [Traduções do ecrã tátil](touchscreen_translations.md) - Escolha polaco, italiano ou português, ou carregue uma tradução personalizada
- [HTTPS](https.md) - Configure certificados de servidor e autenticação opcional de cliente
- [Syncthing](syncthing.md) - Sincronize pastas selecionadas com dispositivos de confiança
- [Perguntar à IA](assistant.md) - Verifique o estado da impressora e encontre guias locais com um modelo opcional do navegador
- Suporte de imagens sequenciais - Grave vídeos de impressões com imagens sequenciais e limpeza automática
- [Ferramenta de recuperação de imagens sequenciais](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Recupere vídeos de imagens sequenciais que não podem ser reproduzidos

**Personalização do Klipper:**

- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md) - Adicione ficheiros de configuração personalizados através do Fluidd/Mainsail
- [Rotinas de impressão do Klipper](klipper_hooks.md) - Responda a `PRINT_START`, `PRINT_END` e `CANCEL_PRINT` sem modificar as macros originais
- [Correção de esquadria](skew_correction.md) - Corrija uma estrutura XY fora de esquadria com `skew_correction` do Klipper e uma rotina de impressão
- [Ajustes do Klipper](tweaks.md) - [Otimizações experimentais dos controladores TMC](tweaks.md#tmc-autotune), [corrente reduzida](tweaks.md#tmc-reduced-current), [seleção de mesa aquecida](tweaks.md#heated-bed-type) e [processamento de objetos para malha adaptativa](tweaks.md#object-processing-for-adaptive-mesh)
- [Camada AFC-Lite](afc-lite.md) - Camada experimental de compatibilidade da interface AFC para Fluidd/Mainsail
- [Anycubic ACE através do multiACE](multiace.md) - Suporte experimental Anycubic ACE no perfil de lançamento `extended-multiace`
- [Aquecedor da câmara Panda Breath](panda_breath.md) - Integração do aquecedor da câmara e filtro de ar BIQU Panda Breath de 300 W através de `heater_generic` do Klipper
- [Alimentadores de filamento](filament_feeders.md) - Seleção da configuração dos alimentadores, incluindo pré-carregamento de filamento mais longo para o [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini), sem editar manualmente `filament_feed.py` ou `printer.cfg`
- [Contornar cabeça de impressão avariada](faulty_toolhead.md) - Desvio temporário para o termístor avariado de uma cabeça de impressão, permitindo continuar a usar as restantes
- [Mudar de cabeça durante a impressão](switch_print_extruder.md) - Passe manualmente uma impressão em curso para outra cabeça com `SWITCH_PRINT_EXTRUDER`
- [Cabeça de reserva](backup_toolhead.md) - Continue uma impressão noutra cabeça quando uma bobina encravar ou acabar
- [Suporte de etiquetas RFID de filamento](design/rfid.md) - Suporte NTAG213/215/216 para o [formato OpenSpool](design/openspool.md)
- [Deteção alternativa de filamento](design/rfid.md#enabling-openrfid) - Implementações alternativas de deteção com suporte alargado de bobinas e etiquetas da Bambu, Creality, Anycubic e outros
- [Integração Spoolman](spoolman.md) - Sincronização automática de metadados de filamento e acompanhamento de bobinas através do Spoolman, identificando bobinas por ID ou UID de cartão RFID, com [aplicações complementares da comunidade](spoolman.md#apps) para etiquetar e associar bobinas
- [Guia de configuração de etiquetas NFC e Spoolman](nfc_spoolman_setup.md) - Guia passo a passo para etiquetar bobinas e acompanhá-las no Spoolman

**Monitorização e notificações:**

- [Monitorização](monitoring.md) - Integração com Prometheus, Home Assistant, DataDog e outros sistemas de monitorização
- [Notificações push](notifications.md) - Notificações de impressão, progresso e erros com imagens da câmara e códigos de erro através de [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, email ou webhook, configuradas no Firmware Config
- Notificações Moonraker Apprise - Envie notificações de impressão para Discord, Telegram, Slack e mais de 90 serviços ([notificadores personalizados](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Acesso remoto:**

- [Acesso remoto por VPN](vpn.md) - Acesso remoto seguro através do Tailscale
- [Acesso remoto pela nuvem](cloud.md) - Serviço de acesso remoto pela nuvem para impressoras 3D

## Suporte {#support}

Comunique [problemas do ForgeU1](https://github.com/bloodf/ForgeU1/issues) no GitHub. Consulte [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md) para ver os contribuidores dos lançamentos.
