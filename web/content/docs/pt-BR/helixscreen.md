---
title: "Interface de tela sensível ao toque HelixScreen (experimental)"
---

# Interface de tela sensível ao toque HelixScreen (experimental) {#helixscreen-touchscreen-gui-experimental}

Substitua a interface original da tela sensível ao toque da Snapmaker pelo [HelixScreen](https://github.com/prestonbrown/helixscreen), uma interface Klipper de terceiros para tela sensível ao toque.

> **Nota**: O HelixScreen é baixado sob demanda quando selecionado pelo usuário. Consulte
> [projeto de integração de terceiros](design/third_party.md) para detalhes sobre como
> componentes externos são gerenciados.

> **Aviso**: Este recurso é experimental e substitui totalmente a interface original.
> Recursos da tela Snapmaker que não fazem parte do HelixScreen ficam indisponíveis
> enquanto ele estiver selecionado. Basta uma configuração para voltar à interface original.

## Opções {#options}

- **snapmaker** - Interface original da tela sensível ao toque Snapmaker (padrão)
- **helixscreen** - HelixScreen

## Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Componentes Snapmaker e selecione HelixScreen em Interface da tela sensível ao toque. Isso baixa e instala o HelixScreen (~46 MB em `/oem/apps/helixscreen`) e reinicia a impressora para aplicar — a interface só é trocada durante a inicialização de `lmd`.

Selecionar Snapmaker novamente remove `/oem/apps/helixscreen` e reinicia, portanto voltar ao HelixScreen o baixa novamente.

## Configuração manual (avançado) {#manual-setup-advanced}

Requer [acesso SSH](ssh_access.md) à impressora.

**Etapa 1:** Baixe o HelixScreen (requer conexão com a internet):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Etapa 2:** Edite `extended/extended2.cfg` e defina `gui`:

```ini
[components]
gui: helixscreen
```

**Etapa 3:** Reinicie.

## Como funciona {#how-it-works}

A interface original é `/usr/bin/gui`, iniciada e supervisionada por `/usr/bin/lmd` a partir de um caminho compilado no binário — não há script init nem inicializador para redirecionar. Por isso, o hook `/etc/hooks/lmd.d/30-helixscreen.sh` monta por bind o binário `helix-screen` sobre `/usr/bin/gui` antes de `lmd` iniciar, para que `lmd` execute e supervisione o HelixScreen exatamente como faria com a interface original. O binário original nunca é iniciado, portanto nunca assume o controle mestre do DRM e a tela é transferida corretamente.

A montagem bind é aplicada em cada inicialização de `lmd` e existe apenas na memória, portanto selecionar `snapmaker` (ou reiniciar sem a configuração) restaura o comportamento original sem necessidade de desfazer alterações em disco.

A [Tela remota](remote_screen.md) continua funcionando: o HelixScreen renderiza por DRM e nunca grava no framebuffer que `fb-http` captura, então é instruído a espelhar cada quadro renderizado em `/dev/fb0`.

## Configurações {#settings}

O HelixScreen grava suas configurações, temas e atribuições de carretéis em `printer_data/config/extended/helixscreen/`, para que persistam após reinicialização e atualização do firmware. Por padrão, ele os manteria em seu próprio diretório de instalação, substituído sempre que uma nova versão é baixada.

O diretório é movido para outro local por `extended-recover` e removido por `full-recover`, junto com o restante da configuração estendida — consulte [Persistência de dados](data_persistence.md).

## Detecção de defeitos por IA {#ai-defect-detection}

A detecção integrada de defeitos por IA (`defect_detection.py` e o backend de câmera `lmd`) permanece ativa quando `gui: helixscreen` está selecionado. Como o HelixScreen não oferece o menu original de configurações de IA, alterne a detecção principal, detecção de espaguete, verificações da mesa e detecção de acúmulo no bico no Firmware Config (**Detecção de defeitos por IA**) ou via `/server/ai_detection/status` e `/server/ai_detection/config` (consulte [APIs e contratos do U1 Extended](u1_apis.md)).

## Limitações conhecidas {#known-limitations}

- **A câmera não deve estar definida como Desativada.** Nesse caso, `lmd` não é iniciado
  e é ele que inicia a interface — isso também se aplica à interface original.
