---
title: "Hooks de serviço"
---

# Hooks de serviço {#service-hooks}

Este é o contrato de extensão das overlays do firmware. Substitui patches de funcionalidades nos scripts de inicialização de serviços originais por ficheiros de hook geridos independentemente.

Os scripts de inicialização do Klipper, Moonraker e LMD carregam hooks de shell opcionais antes de tratar uma ação de serviço. Os hooks fornecem um ponto de extensão estável para funcionalidades do firmware e overlays locais sem acrescentar patches aos scripts de inicialização originais.

| Serviço | Diretório de hooks |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Cada ficheiro `*.sh` legível é carregado por ordem lexical. Um hook recebe a ação do serviço como `$1`: `start`, `stop` ou `restart`. Os hooks partilham o ambiente de shell do script de inicialização, pelo que podem ajustar variáveis de ambiente exportadas ou variáveis do serviço antes do seu arranque.

Utilize prefixos numéricos nos nomes de ficheiros quando a ordem for relevante. Por exemplo, `20-camera-selection.sh` é executado após `10-firmware-imposter.sh`.

## Exemplo {#example}

Crie `/etc/hooks/moonraker.d/10-example.sh`:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Os hooks que tenham de impedir intencionalmente uma ação podem utilizar `exit 0`; isto termina com sucesso o script de inicialização que o invocou. Não utilize `exit` para configuração normal, pois impede a execução dos hooks seguintes e da ação de serviço original.
