---
title: "Notificações push"
---

# Notificações push {#push-notifications}

Notificações de impressão, progresso, erros e filamento com imagens da câmera, enviadas por ntfy, Pushover, Gotify, Telegram, Discord, e-mail ou webhook. O texto e a imagem de cada notificação podem ser editados, e você pode adicionar suas próprias notificações.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*Notificação de impressão concluída*

O [pushraker](https://github.com/noon92/pushraker) está integrado ao firmware, mas nada é enviado até que você o configure: abra **Push Notifications** na lista de links no topo do [Firmware Config](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*Editor de modelos de notificação*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*Filamento insuficiente por e-mail*

## Problemas conhecidos {#known-issues}

1. Erro (até `pushraker` 0.4.7): Se o e-mail estiver ativado como único destino de notificações, a interface de configurações se recusará a salvar.  
   Solução alternativa: Ative as notificações push em `Push`, adicione um servidor `ntfy` fictício, como `https://example.invalid`, ou clique em `Use public server`. Depois, desative as notificações push e clique em salvar. Nenhuma notificação será enviada pelo ntfy (confirmado pelos registros).

## Documentação do pushraker {#pushraker-documentation}

- [Configuração](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Escolha de um serviço](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Edição de notificações](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Notificações personalizadas](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Solução de problemas](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Guia completo](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Dúvidas e ideias: [canal pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) no Discord da Snapmaker.
