---
title: "Acesso remoto pela nuvem (experimental)"
---

# Acesso remoto pela nuvem (experimental) {#cloud-remote-access-experimental}


Controle remotamente a impressora usando fornecedores de acesso remoto na nuvem.

> **Nota**: Os fornecedores de nuvem são descarregados a pedido quando ativados pelo utilizador. Consulte [conceção da integração de terceiros](design/third_party.md) para detalhes sobre a gestão de componentes externos.

> **Aviso**: Esta funcionalidade é experimental. Os serviços de nuvem consomem recursos adicionais de CPU e memória, o que pode afetar a qualidade ou fiabilidade durante impressões ativas. Recomenda-se acompanhar atentamente o desempenho do sistema.

## Fornecedores suportados {#supported-providers}

- **none** - Acesso à nuvem desativado (predefinição)
- **octoeverywhere** - Acesso remoto através de [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Aceda remotamente à impressora a partir de qualquer lugar
- Deteção de falhas de impressão por IA e notificações
- Transmissão de webcam e timelapse
- Não requer encaminhamento de portas nem configuração VPN

### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Remote Access e selecione OctoEverywhere em Cloud Provider. Isto descarrega e instala automaticamente o plugin OctoEverywhere e apresenta instruções para associar a conta.

### Configuração manual (avançado) {#manual-setup-advanced}

**Passo 1:** Descarregue o OctoEverywhere (requer ligação à internet):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Passo 2:** Edite `extended/extended2.cfg` e defina `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**Passo 3:** Inicie o serviço de nuvem:
```bash
/etc/init.d/S99cloud restart
```

**Passo 4:** Associe a conta descarregando `octoeverywhere.log` do Mainsail ou Fluidd para encontrar o URL de associação. Abra o URL no navegador para associar a impressora à sua conta OctoEverywhere.com.

**Precisa de ajuda?** Visite [Apoio OctoEverywhere para Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
