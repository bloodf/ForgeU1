---
title: "Acesso remoto à tela"
---

# Acesso remoto à tela {#remote-screen-access}


Visualize e controle a tela sensível ao toque da impressora remotamente de qualquer navegador web.

## Recursos {#features}

- Espelhamento em tela cheia com suporte a controle por toque
- Funciona em navegadores de computadores, tablets e telefones
- Autenticação herdada do Fluidd/Mainsail
- Suporte a aplicativo web progressivo (PWA)

## Acesso {#access}

Após ativar: `http://<printer-ip>/screen/`

## Ativar a tela remota {#enabling-remote-screen}

A tela remota está desativada por padrão.

### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Web e ative o acesso remoto à tela.

### Configuração manual (avançado) {#manual-setup-advanced}

**Etapa 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` e defina remote_screen como true:
```ini
[web]
remote_screen: true
```

**Etapa 2:** Edite `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` e defina enabled como true:
```ini
[webcam gui]
enabled: true
```

**Etapa 3:** Reinicie a impressora para aplicar as alterações.

**Edição pelo Fluidd/Mainsail:**
1. Ative o **Modo avançado** nas configurações da impressora
2. Abra a aba Configuração do Fluidd/Mainsail
3. Edite os arquivos de configuração
4. Salve e reinicie

**Edição via SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Diagnóstico {#troubleshooting}

**Tela remota inacessível:**
- Verifique se a tela remota está ativada nos dois arquivos de configuração
- Reinicie a impressora após ativar
- Verifique se as interfaces web Fluidd/Mainsail funcionam normalmente

**A tela parece congelada:**
- Atualize a página do navegador
- Verifique se a tela física da impressora responde
- Reinicie o serviço: `ssh lava@<printer-ip>` e depois `sudo /etc/init.d/S99fb-http restart`

## Modo somente visualização {#view-only-mode}

Alterne **Modo de tela remota** em **Web** no [firmware-config](firmware_config.md) para mudar entre `Control (Touch Enabled)` e `View Only (Touch Blocked)`. A configuração persiste em `[web] remote_screen_view_only` de `extended2.cfg` e controla `/run/remote-screen-view-only`:

- `GET /screen/mode` retorna `{"view_only":true}` ou `{"view_only":false}` (autenticado).
- No modo somente visualização, `/screen/touch` retorna `403` enquanto `/screen/snapshot` e `/screen/stream` continuam fornecendo quadros.

## Detalhes técnicos {#technical-details}

A tela remota usa um servidor HTTP Python leve (`fb-http.py`), servido pelo nginx, que captura imagens do framebuffer e processa entradas de toque. Para detalhes de implementação, consulte o [README da overlay](../overlays/firmware-extended/61-app-remote-screen/README.md).
