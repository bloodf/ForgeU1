---
title: "Hooks de impressão do Klipper"
---

# Hooks de impressão do Klipper {#klipper-print-hooks}

O ForgeU1 aplica uma correção a `fluidd.cfg` para adicionar um sistema de hooks para `PRINT_START`, `PRINT_END` e `CANCEL_PRINT`. As funcionalidades e macros personalizadas podem reagir a eventos do ciclo de impressão sem alterar qualquer macro original.

## Como funciona {#how-it-works}

No fim de `PRINT_START`, em `PRINT_END` e em `CANCEL_PRINT`, a macro corrigida chama `RUN_PRINT_HOOKS` (fornecido por `klippy/extras/print_hooks.py`) quando `print_hooks` está carregado. Cada `gcode_macro` correspondente é executado isoladamente: um hook que falhe regista um erro e apresenta uma mensagem na consola sem interromper os hooks seguintes, `TURN_OFF_HEATERS` ou `CANCEL_PRINT_BASE`.

| Evento | Prefixo do hook | Chamado |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **após** o original |
| `PRINT_END` | `_PRINT_END_` | **antes** do original |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **após** `CANCEL_PRINT_BASE`, `M400` e `TURN_OFF_HEATERS` |

`_PRINT_END_` é executado antes do estacionamento e de desligar os aquecedores, para que os hooks de limpeza possam terminar antes da paragem. `_CANCEL_PRINT_` é executado após `CANCEL_PRINT_BASE`, `M400` e `TURN_OFF_HEATERS`, pelo que os aquecedores já estão desligados quando os hooks de cancelamento são executados.

A funcionalidade pode ser ativada ou desativada em Firmware Config, em **Tweaks > Klipper Lifecycle Hooks** (`[print_hooks] enabled` em `extended/klipper/01_print_hooks.cfg`).

## Registar um hook {#registering-a-hook}

Crie um `gcode_macro` com o prefixo correspondente em qualquer ficheiro `.cfg` carregado pelo Klipper. Recomenda-se colocá-lo em `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Não é necessário alterar nenhuma macro existente. Os hooks são detetados durante a execução a partir da configuração ativa.

## Ordem dos hooks {#hook-ordering}

Os hooks são detetados através de `printer.lookup_objects('gcode_macro')` e executados por ordem alfabética do nome da macro. Se a ordem dos hooks for relevante, use um prefixo numérico no nome da macro (por exemplo, `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Passagem de parâmetros {#passing-parameters}

Os hooks não recebem parâmetros. Se um hook precisar de valores fornecidos pelo slicer (por exemplo, a temperatura da mesa), leia-os de `printer.configfile.settings` ou através de uma variável `gcode_macro` partilhada.

## Exemplo: LED da cavidade {#example-cavity-led}

Ligue o LED da cavidade quando uma impressão começa e desligue-o quando termina ou é cancelada.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
