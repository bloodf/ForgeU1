---
title: "Hooks de impressão do Klipper"
---

# Hooks de impressão do Klipper {#klipper-print-hooks}

O ForgeU1 aplica um patch a `fluidd.cfg` para adicionar um sistema de hooks para `PRINT_START`, `PRINT_END` e `CANCEL_PRINT`. Recursos e macros personalizados podem responder a eventos do ciclo de vida da impressão sem modificar nenhuma macro original.

## Como funciona {#how-it-works}

Ao final de `PRINT_START`, em `PRINT_END` e em `CANCEL_PRINT`, a macro modificada chama `RUN_PRINT_HOOKS` (fornecido por `klippy/extras/print_hooks.py`) quando `print_hooks` está carregado. Cada `gcode_macro` correspondente é executado isoladamente: um hook com falha registra um erro e emite uma mensagem no console sem interromper hooks posteriores, `TURN_OFF_HEATERS` ou `CANCEL_PRINT_BASE`.

| Evento | Prefixo do hook | Chamado |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **após** o original |
| `PRINT_END` | `_PRINT_END_` | **antes** do original |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **após** `CANCEL_PRINT_BASE`, `M400` e `TURN_OFF_HEATERS` |

`_PRINT_END_` é executado antes de estacionar e desligar os aquecedores para que os hooks de limpeza terminem antes do desligamento. `_CANCEL_PRINT_` é executado após `CANCEL_PRINT_BASE`, `M400` e `TURN_OFF_HEATERS` para que os aquecedores já estejam desligados quando os hooks de cancelamento forem executados.

O recurso pode ser ativado ou desativado no Firmware Config em **Ajustes > Hooks de ciclo de vida do Klipper** (`[print_hooks] enabled` em `extended/klipper/01_print_hooks.cfg`).

## Registrar um hook {#registering-a-hook}

Crie um `gcode_macro` com o prefixo correspondente dentro de qualquer arquivo `.cfg` carregado pelo Klipper. O local recomendado é `extended/klipper/`.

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

Nenhuma macro existente precisa ser modificada. Os hooks são descobertos em tempo de execução na configuração ativa.

## Ordem dos hooks {#hook-ordering}

Os hooks são descobertos por `printer.lookup_objects('gcode_macro')` e executados em ordem alfabética pelo nome da macro. Se a ordem entre hooks importar, use um prefixo numérico no nome da macro (por exemplo, `_PRINT_END_10_SPOOLMAN`, `_PRINT_END_20_NOTIFY`).

## Passagem de parâmetros {#passing-parameters}

Hooks não recebem parâmetros. Se um hook precisar de valores fornecidos pelo fatiador (por exemplo, temperatura da mesa), leia-os de `printer.configfile.settings` ou por uma variável `gcode_macro` compartilhada.

## Exemplo: LED da câmara {#example-cavity-led}

Ligue o LED da câmara quando uma impressão começar e desligue-o quando terminar ou for cancelada.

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
