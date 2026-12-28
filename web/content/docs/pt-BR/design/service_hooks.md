---
title: "Hooks de serviço"
---

# Hooks de serviço {#service-hooks}

Este é o contrato de extensão para overlays de firmware. Ele substitui patches de recursos nos scripts de inicialização de serviços originais por arquivos de hook mantidos de forma independente.

Os scripts de inicialização do Klipper, Moonraker e LMD carregam hooks de shell opcionais antes de executar uma ação de serviço. Os hooks fornecem um ponto de extensão estável para recursos do firmware e overlays locais sem adicionar novos patches aos scripts de inicialização originais.

| Serviço | Diretório de hooks |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Cada arquivo `*.sh` legível é carregado em ordem lexicográfica. Um hook recebe a ação do serviço como `$1`: `start`, `stop` ou `restart`. Hooks compartilham o ambiente de shell do script de inicialização, portanto podem ajustar variáveis de ambiente exportadas ou variáveis de serviço antes de o serviço iniciar.

Use prefixos numéricos nos nomes de arquivo quando a ordem for importante. Por exemplo, `20-camera-selection.sh` executa após `10-firmware-imposter.sh`.

## Exemplo {#example}

Crie `/etc/hooks/moonraker.d/10-example.sh`:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Hooks que precisam impedir uma ação intencionalmente podem usar `exit 0`; isso encerra o script de inicialização invocador com sucesso. Não use `exit` para configuração normal, pois isso impede a execução dos hooks seguintes e da ação original do serviço.
