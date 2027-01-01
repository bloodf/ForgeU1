---
title: "Versões da impressora"
---

# Versões da impressora {#printer-versions}

A U1 vem com duas placas principais. `S60klipper` lê o modelo do chip da MCU principal e escolhe a configuração do Klipper. `S99firmware-config` lê o mesmo modelo e cria um arquivo de sinalização para que os recursos possam distinguir as placas.

| Sinalizador | MCU principal | Configuração Klipper | Drivers X, Y e Z |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

O chip é o modelo informado por `/home/lava/bin/systemUpgrade.sh show-model mcu0`. Ele pode ser diferente do nome do arquivo de firmware: o arquivo original para `printer-v1` é `at32f403a.bin`, mas informa `stm32f103xe`.

## Outros modelos {#other-models}

Qualquer outro modelo não recebe sinalizador, e um aviso com o modelo é registrado. `S60klipper` ainda inicia o Klipper com `printer.cfg` nele. Para oferecer suporte a uma nova placa principal, adicione seu modelo a `detect_printer_version` em `S99firmware-config` e à tabela acima.

## Quando os sinalizadores existem {#when-the-flags-exist}

- `S99firmware-config` cria um deles a cada inicialização, antes da interface web. Os sinalizadores desaparecem após uma reinicialização.
- Se o modelo não puder ser lido, por exemplo porque o Klipper está parado e a MCU está desligada, ele tenta novamente por cerca de 5 segundos.
  Ele não tenta novamente para um modelo que não reconhece.
- Se não conseguir identificar a placa principal, registra um aviso e mantém o sinalizador de uma inicialização anterior, se houver.
- Sem sinalizador, recursos exclusivos de uma versão permanecem ocultos.
- O Klipper inicia antes da existência dos sinalizadores, portanto não os use em hooks `klipper.d`.

## Marcar um recurso {#marking-a-feature}

Defina `if` na função `firmware-config` para mostrá-la somente em uma versão:

```yaml
if: test -e /var/run/printer-v1
```

Use `printer-v2` para recursos da placa principal `gd32h757`. Sempre verifique o sinalizador que deve existir, não a ausência do outro. Combine-o com outras condições em uma lista, ou com `any`/`all` (consulte [funções do Firmware Config](../development.md#firmware-config-functions)).

`if` apenas oculta a configuração. Não remove arquivos que a configuração já criou.

## Alterar a configuração do Klipper {#changing-the-klipper-config}

Patches em `printer.cfg` não se aplicam a `printer_v2.cfg`. Aplique patches aos dois arquivos e use os pinos de cada arquivo original. Arquivos em `extended/klipper/` são carregados em ambos, portanto devem usar apenas seções existentes nos dois, a menos que a configuração que os cria seja limitada a uma versão.
