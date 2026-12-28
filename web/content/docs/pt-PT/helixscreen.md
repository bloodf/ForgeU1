---
title: "Interface tátil HelixScreen (experimental)"
---

# Interface tátil HelixScreen (experimental) {#helixscreen-touchscreen-gui-experimental}

Substitua a interface tátil original da Snapmaker por [HelixScreen](https://github.com/prestonbrown/helixscreen), uma interface tátil Klipper de terceiros.

> **Nota**: O HelixScreen é descarregado a pedido quando selecionado pelo utilizador. Consulte
> [conceção da integração de terceiros](design/third_party.md) para detalhes sobre como
> são geridos os componentes externos.

> **Aviso**: Esta funcionalidade é experimental e substitui totalmente a interface original.
> As funcionalidades do ecrã Snapmaker que não fazem parte do HelixScreen ficam indisponíveis
> enquanto este estiver selecionado. Voltar à interface original requer apenas uma alteração de definição.

## Opções {#options}

- **snapmaker** - Interface tátil original Snapmaker (predefinição)
- **helixscreen** - HelixScreen

## Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Snapmaker Components e selecione HelixScreen em Touchscreen GUI. Isto descarrega e instala o HelixScreen (~46 MB em `/oem/apps/helixscreen`) e reinicia a impressora para aplicar — a interface só é substituída enquanto `lmd` arranca.

Selecionar novamente Snapmaker remove `/oem/apps/helixscreen` e reinicia, pelo que voltar ao HelixScreen implica descarregá-lo novamente.

## Configuração manual (avançado) {#manual-setup-advanced}

Requer [acesso SSH](ssh_access.md) à impressora.

**Passo 1:** Descarregue o HelixScreen (requer ligação à internet):

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Passo 2:** Edite `extended/extended2.cfg` e defina `gui`:

```ini
[components]
gui: helixscreen
```

**Passo 3:** Reinicie.

## Como funciona {#how-it-works}

A interface original é `/usr/bin/gui`, criada e supervisionada por `/usr/bin/lmd` a partir de um caminho compilado no binário — não há script de inicialização nem lançador para redirecionar. O hook `/etc/hooks/lmd.d/30-helixscreen.sh` monta, por isso, o binário `helix-screen` sobre `/usr/bin/gui` antes de `lmd` arrancar, para que `lmd` execute e supervisione o HelixScreen exatamente como faria com a interface original. O binário original nunca arranca, pelo que nunca assume o controlo DRM e o ecrã é transferido corretamente.

A montagem é aplicada em cada arranque de `lmd` e existe apenas em memória, pelo que selecionar `snapmaker` (ou reiniciar sem a definição) restaura o comportamento original sem nada a desfazer no disco.

O [Ecrã remoto](remote_screen.md) continua a funcionar: o HelixScreen desenha através de DRM e nunca escreve na framebuffer capturada por `fb-http`, pelo que lhe é pedido que espelhe cada imagem desenhada em `/dev/fb0`.

## Definições {#settings}

O HelixScreen escreve as suas definições, temas e atribuições de bobinas em `printer_data/config/extended/helixscreen/`, para que persistam após reinícios e atualizações do firmware. Por predefinição, guardá-los-ia no seu próprio diretório de instalação, que é substituído sempre que uma nova versão é descarregada.

O diretório é movido por `extended-recover` e removido por `full-recover`, juntamente com o resto da configuração alargada — consulte [Persistência de dados](data_persistence.md).

## Deteção de defeitos por IA {#ai-defect-detection}

A deteção de defeitos por IA integrada (`defect_detection.py` e o backend de câmara `lmd`) permanece ativa quando `gui: helixscreen` está selecionado. Como o HelixScreen não expõe o menu original de definições de IA, alterne a deteção principal, deteção de esparguete, verificações da mesa e deteção de acumulação no bico no Firmware Config (**AI Defect Detection**) ou através de `/server/ai_detection/status` e `/server/ai_detection/config` (consulte [APIs e contratos U1 Extended](u1_apis.md)).

## Limitações conhecidas {#known-limitations}

- **A câmara não pode estar definida como Disabled.** `lmd` não arranca de todo nesse
  caso, e é este que inicia a interface — isto também se aplica à interface original.
