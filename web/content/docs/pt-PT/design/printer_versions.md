---
title: "Versões da impressora"
---

# Versões da impressora {#printer-versions}

A U1 existe com duas placas principais. `S60klipper` lê o modelo do chip do MCU principal e escolhe a configuração Klipper. `S99firmware-config` lê o mesmo modelo e cria um ficheiro de sinalização, para que as funcionalidades possam distinguir as placas.

| Sinalização | MCU principal | Configuração Klipper | Drivers X, Y e Z |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

O chip é o modelo que `/home/lava/bin/systemUpgrade.sh show-model mcu0` apresenta. Pode diferir do nome do ficheiro de firmware: o ficheiro original para `printer-v1` é `at32f403a.bin`, mas comunica `stm32f103xe`.

## Outros modelos {#other-models}

Qualquer outro modelo não recebe sinalização e é registado um aviso com o modelo. `S60klipper` continua a iniciar o Klipper com `printer.cfg` nesse modelo. Para suportar uma nova placa principal, adicione o respetivo modelo a `detect_printer_version` em `S99firmware-config` e à tabela acima.

## Quando existem as sinalizações {#when-the-flags-exist}

- `S99firmware-config` cria uma delas sempre que inicia, antes da interface Web. As sinalizações desaparecem após um reinício.
- Se o modelo não puder ser lido, por exemplo porque o Klipper está parado e o MCU desligado, volta a tentar durante cerca de 5 segundos.
  Não volta a tentar para um modelo que não reconhece.
- Se não conseguir identificar a placa principal, regista um aviso e mantém a sinalização de um arranque anterior, se existir.
- Sem sinalização, as funcionalidades de uma única versão permanecem ocultas.
- O Klipper inicia antes de existirem as sinalizações, pelo que não as deve utilizar em hooks `klipper.d`.

## Identificar uma funcionalidade {#marking-a-feature}

Defina `if` na função `firmware-config` para a apresentar apenas numa versão:

```yaml
if: test -e /var/run/printer-v1
```

Utilize `printer-v2` para funcionalidades da placa principal `gd32h757`. Verifique sempre a sinalização que tem de existir, não a ausência da outra. Combine-a com outras condições numa lista, ou com `any`/`all` (consulte [funções do Firmware Config](../development.md#firmware-config-functions)).

`if` apenas oculta a definição. Não remove ficheiros que a definição já tenha criado.

## Alterar a configuração do Klipper {#changing-the-klipper-config}

Os patches de `printer.cfg` não se aplicam a `printer_v2.cfg`. Aplique patches a ambos os ficheiros e obtenha os pinos de cada ficheiro original. Os ficheiros em `extended/klipper/` são carregados em ambos, pelo que só devem utilizar secções existentes em ambos, exceto se a definição que os cria estiver limitada a uma versão.
