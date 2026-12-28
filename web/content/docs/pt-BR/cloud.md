---
title: "Acesso remoto pela nuvem (experimental)"
---

# Acesso remoto pela nuvem (experimental) {#cloud-remote-access-experimental}


Controle sua impressora remotamente usando provedores de acesso remoto na nuvem.

> **Nota**: Provedores de nuvem são baixados sob demanda quando ativados pelo usuário. Consulte [projeto de integração de terceiros](design/third_party.md) para detalhes sobre como componentes externos são gerenciados.

> **Aviso**: Este recurso é experimental. Serviços de nuvem consomem CPU e memória adicionais, o que pode afetar a qualidade ou confiabilidade durante impressões em andamento. Recomenda-se monitorar atentamente o desempenho do sistema.

## Provedores suportados {#supported-providers}

- **none** - Acesso à nuvem desativado (padrão)
- **octoeverywhere** - Acesso remoto via [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Acesse sua impressora remotamente de qualquer lugar
- Detecção de falhas de impressão por IA e notificações
- Transmissão de webcam e timelapse
- Não requer encaminhamento de portas nem configuração de VPN

### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Acesso remoto e selecione OctoEverywhere em Provedor de nuvem. Isso baixará e instalará automaticamente o plugin OctoEverywhere e exibirá as instruções de associação da conta.

### Configuração manual (avançado) {#manual-setup-advanced}

**Etapa 1:** Baixe o OctoEverywhere (requer conexão com a internet):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Etapa 2:** Edite `extended/extended2.cfg` e defina `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**Etapa 3:** Inicie o serviço de nuvem:
```bash
/etc/init.d/S99cloud restart
```

**Etapa 4:** Associe sua conta baixando `octoeverywhere.log` do Mainsail ou Fluidd para encontrar a URL de associação. Abra a URL no navegador para associar sua impressora à conta OctoEverywhere.com.

**Precisa de ajuda?** Visite o [suporte OctoEverywhere para Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
