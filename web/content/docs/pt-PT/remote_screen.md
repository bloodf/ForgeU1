---
title: "Acesso remoto ao ecrã"
---

# Acesso remoto ao ecrã {#remote-screen-access}


Veja e controle remotamente o ecrã tátil da impressora a partir de qualquer navegador.

## Funcionalidades {#features}

- Espelhamento completo do ecrã com suporte de controlo tátil
- Funciona em navegadores de computador, tablet e telemóvel
- Autenticação herdada do Fluidd/Mainsail
- Suporte de aplicação web progressiva (PWA)

## Acesso {#access}

Depois de ativado: `http://<printer-ip>/screen/`

## Ativar o ecrã remoto {#enabling-remote-screen}

O ecrã remoto está desativado por predefinição.

### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Web e ative Remote Screen Access.

### Configuração manual (avançado) {#manual-setup-advanced}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` e defina remote_screen como true:
```ini
[web]
remote_screen: true
```

**Passo 2:** Edite `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` e defina enabled como true:
```ini
[webcam gui]
enabled: true
```

**Passo 3:** Reinicie a impressora para aplicar as alterações.

**Editar através do Fluidd/Mainsail:**
1. Ative **Advanced Mode** nas definições da impressora
2. Abra o separador Configuration do Fluidd/Mainsail
3. Edite os ficheiros de configuração
4. Guarde e reinicie

**Editar por SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Resolução de problemas {#troubleshooting}

**Ecrã remoto inacessível:**
- Verifique se o ecrã remoto está ativo em ambos os ficheiros de configuração
- Reinicie a impressora após ativar
- Verifique se as interfaces web Fluidd/Mainsail funcionam normalmente

**O ecrã parece bloqueado:**
- Atualize a página no navegador
- Verifique se o ecrã físico da impressora responde
- Reinicie o serviço: `ssh lava@<printer-ip>` e depois `sudo /etc/init.d/S99fb-http restart`

## Modo apenas de visualização {#view-only-mode}

Altere **Remote Screen Mode** no [firmware-config](firmware_config.md), em **Web**, para alternar entre `Control (Touch Enabled)` e `View Only (Touch Blocked)`. A definição persiste em `[web] remote_screen_view_only` de `extended2.cfg` e controla `/run/remote-screen-view-only`:

- `GET /screen/mode` devolve `{"view_only":true}` ou `{"view_only":false}` (autenticado).
- No modo apenas de visualização, `/screen/touch` devolve `403` enquanto `/screen/snapshot` e `/screen/stream` continuam a servir imagens.

## Detalhes técnicos {#technical-details}

O ecrã remoto usa um servidor HTTP Python leve (`fb-http.py`), servido através do nginx, que captura imagens da framebuffer e processa entrada tátil. Para detalhes de implementação, consulte o [README da overlay](../overlays/firmware-extended/61-app-remote-screen/README.md).
