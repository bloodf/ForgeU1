---
title: "Acesso remoto por VPN (experimental)"
---

# Acesso remoto por VPN (experimental) {#vpn-remote-access-experimental}

Controle a impressora remotamente através de um fornecedor de VPN.

> **Nota**: Os fornecedores de VPN são descarregados a pedido quando ativados pelo utilizador. Consulte o [desenho da integração de terceiros](design/third_party.md) para saber como são geridos os componentes externos.

> **Aviso**: Esta funcionalidade é experimental. Os serviços VPN consomem recursos adicionais de CPU e memória, o que pode afetar a qualidade ou a fiabilidade durante impressões ativas. Recomenda-se desativar a VPN durante a impressão ou acompanhar atentamente o desempenho do sistema.

## Fornecedores suportados {#supported-providers}

- **none** - VPN desativada (predefinição)
- **tailscale** - Aceda à impressora na sua [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Acesso completo à impressora a partir de qualquer lugar
- Não requer encaminhamento de portas

### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Aceda à interface Web do [firmware-config](firmware_config.md), vá à secção de acesso remoto e selecione Tailscale em fornecedor de VPN. Isto descarrega e instala automaticamente o Tailscale.

### Configuração manual (avançado) {#manual-setup-advanced}

A configuração do Tailscale requer [acesso SSH](ssh_access.md) à impressora.

**Passo 1:** Descarregue o Tailscale (requer ligação à Internet):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Passo 2:** Edite `extended/extended2.cfg` e defina `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Passo 3:** Inicie o serviço VPN:
```bash
/etc/init.d/S99vpn restart
```

**Passo 4:** Inicie sessão na sua tailnet com o [comando tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Nota: Pode utilizar `tailscale up --ssh` para ativar o [SSH do Tailscale](https://tailscale.com/kb/1193/tailscale-ssh) e dispensar palavras-passe e chaves.

### Opcional: ativar certificados SSL {#optional-enable-ssl-certificates}

O Tailscale pode gerar certificados SSL Let's Encrypt para a impressora através do [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Aceda de forma segura a: `https://lava.${YOUR_TAILNET}.ts.net/`

Nota: Da primeira vez que aceder, a geração do certificado demorará um minuto.

Nota: Os utilizadores avançados podem ativar o [Funnel](https://tailscale.com/kb/1223/funnel) para expor o Fluidd/Mainsail à Internet pública. Faça-o apenas se souber exatamente como manter a segurança.
