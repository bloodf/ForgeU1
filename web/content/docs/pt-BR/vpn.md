---
title: "Acesso remoto por VPN (experimental)"
---

# Acesso remoto por VPN (experimental) {#vpn-remote-access-experimental}

Controle sua impressora remotamente usando um provedor de VPN.

> **Nota**: Os provedores de VPN são baixados sob demanda quando ativados pelo usuário. Consulte [projeto de integrações de terceiros](design/third_party.md) para saber como os componentes externos são gerenciados.

> **Aviso**: Este recurso é experimental. Serviços de VPN consomem recursos adicionais de CPU e memória, o que pode afetar a qualidade ou a confiabilidade durante impressões em andamento. Recomenda-se desativar a VPN durante a impressão ou monitorar atentamente o desempenho do sistema.

## Provedores suportados {#supported-providers}

- **none** - VPN desativada (padrão)
- **tailscale** - Acesse sua impressora na sua [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Tenha acesso completo à sua impressora de qualquer lugar
- Não exige redirecionamento de portas

### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Acesse a interface web do [firmware-config](firmware_config.md), vá para a seção Remote Access e selecione Tailscale em VPN Provider. Isso baixará e instalará o Tailscale automaticamente.

### Configuração manual (avançado) {#manual-setup-advanced}

A configuração do Tailscale exige [acesso SSH](ssh_access.md) à impressora.

**Passo 1:** Baixe o Tailscale (exige conexão com a internet):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Etapa 2:** Edite `extended/extended2.cfg` e defina `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Passo 3:** Inicie o serviço de VPN:
```bash
/etc/init.d/S99vpn restart
```

**Passo 4:** Entre na sua tailnet usando o [comando tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Nota: Você pode usar `tailscale up --ssh` para ativar o [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) e dispensar senhas e chaves.

### Opcional: ativar certificados SSL {#optional-enable-ssl-certificates}

O Tailscale pode gerar certificados SSL Let's Encrypt para sua impressora usando o [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Acesse com segurança: `https://lava.${YOUR_TAILNET}.ts.net/`

Nota: Na primeira vez que você acessar, a geração do certificado levará um minuto.

Nota: Usuários avançados podem ativar o [Funnel](https://tailscale.com/kb/1223/funnel) para expor o Fluidd/Mainsail à internet pública. Faça isso somente se souber exatamente como manter a segurança.
