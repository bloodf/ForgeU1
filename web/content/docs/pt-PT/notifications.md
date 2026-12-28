---
title: "Notificações push"
---

# Notificações push {#push-notifications}

Notificações de impressão, progresso, erros e filamento com imagens da câmara, enviadas por ntfy, Pushover, Gotify, Telegram, Discord, correio eletrónico ou webhook. Pode editar o texto e a imagem de cada notificação e adicionar as suas próprias notificações.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Print complete in the ntfy app, with the snapshot taken before the printer parks">

*Notificação de impressão concluída*

O [pushraker](https://github.com/noon92/pushraker) está integrado no firmware, mas não envia nada até ser configurado: abra **Notificações push** na lista de ligações no topo do [Firmware Config](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="The editor for Print started: title, contents, the values they can use, the image, and a preview">

*Editor de modelos de notificação*

<img src="screenshots/pushraker-email.png" width="600" alt="Not enough filament by email, with the spools and the order the printer would use them">

*Filamento insuficiente por correio eletrónico*

## Problemas conhecidos {#known-issues}

1. Erro (até `pushraker` 0.4.7): Se o correio eletrónico for o único destino de notificações ativado, a interface de definições recusa guardar.  
   Solução alternativa: Ative as notificações push em `Push`, adicione um servidor `ntfy` fictício, como `https://example.invalid`, ou clique simplesmente em `Use public server`. Depois, desative as notificações push e clique em guardar. Não será enviada qualquer notificação por ntfy (confirmado nos registos).

## Documentação do pushraker {#pushraker-documentation}

- [Configuração](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Escolher um serviço](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Editar notificações](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Notificações personalizadas](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Resolução de problemas](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Guia completo](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Dúvidas e ideias: o [canal pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) no Discord da Snapmaker.
