---
title: "Desvio de cabeça de impressão com defeito"
---

# Desvio de cabeça de impressão com defeito {#faulty-toolhead-bypass}

Este firmware adiciona duas opções de recuperação no Firmware Config para impressoras Snapmaker U1 com cabeça de impressão danificada:

- **Desviar termistor**: para erro `0003-0523-0000-0002`, quando o
  MCU de uma cabeça de impressão está ativo e se comunica por USB, mas o termistor está com defeito. Baseado no guia oficial da Snapmaker: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **Desviar MCU (desconectado)**: para quando o MCU de uma cabeça de impressão está queimado ou
  seu cabo USB está completamente desconectado, impedindo a comunicação do Klipper. O Klipper original trata isso como falha fatal para toda a impressora — sem esse desvio, uma placa de cabeça queimada paralisa as quatro. Ele redireciona `[mcu]` dessa cabeça para um simulador de software (consulte [Simulador de MCU da cabeça de impressão](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)) em vez da placa real, permitindo que o Klipper inicialize.

## Aviso {#warning}

Ambos os desvios destinam-se apenas a permitir que a impressora inicialize e continue usando as demais cabeças até que a peça danificada seja substituída ou reconectada.

- **Desviar termistor**: não aqueça nem imprima com a cabeça de impressão defeituosa enquanto
  o desvio estiver ativado.
- **Desviar MCU (desconectado)**: o motor de passo e o aquecedor da cabeça de impressão ficam
  totalmente inertes enquanto esse desvio está ativado — ela não pode se mover, extrudar nem aquecer, não se trata apenas de "não aquecer". **Antes de ativar, encaixe a cabeça em sua doca ou remova-a da impressora. Com esse desvio, o Klipper sempre a considera estacionada.**
- Desative o desvio após concluir o reparo.

## Configurar {#configure}

1. Ative o modo avançado na tela da impressora.
2. Abra `http://<printer-ip>/firmware-config/`.
3. Acesse **Configurações -> Diagnóstico**.
4. Use a linha de cada cabeça de impressão afetada:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` ou `Faulty Toolhead 4`.
5. Altere a linha de **Normal** para **Desviar termistor** (MCU ativo,
   termistor com defeito) ou **Desviar MCU (desconectado)** (MCU queimado ou cabo desconectado).
6. O Firmware Config reiniciará o simulador da cabeça de impressão (se aplicável) e
   o Klipper automaticamente.

Para desfazer após substituir a peça defeituosa, volte a linha de cada cabeça afetada para **Normal**.

## O que Desviar termistor altera {#what-bypass-thermistor-changes}

Para a cabeça de impressão selecionada, a substituição:

- remapeia a temperatura `sensor_pin` da extrusora para `PC5`
- aumenta `max_temp` da extrusora para `999`
- define `max_power` da extrusora como `0.000001` porque o Klipper rejeita `0`
- define `heater_temp` do ventilador correspondente de resfriamento do bico como `999`
- define `fan_speed` do ventilador correspondente de resfriamento do bico como `0`
- altera a última entrada `stepped_temp_table` de `260, 0.9` para `260, 0`

Mapeamento das cabeças de impressão:

- Cabeça de impressão 1 -> `[extruder]` e `[heater_fan e0_nozzle_fan]`
- Cabeça de impressão 2 -> `[extruder1]` e `[heater_fan e1_nozzle_fan]`
- Cabeça de impressão 3 -> `[extruder2]` e `[heater_fan e2_nozzle_fan]`
- Cabeça de impressão 4 -> `[extruder3]` e `[heater_fan e3_nozzle_fan]`

## O que Desviar MCU (desconectado) altera {#what-bypass-mcu-disconnected-changes}

Para a cabeça de impressão selecionada, a substituição:

- redireciona `serial` de `[mcu eN]` para um processo simulador de MCU fictício em vez
  do dispositivo serial USB físico (ausente)
- redireciona o sensor de doca `pin` de `[park_detector extruderN]` para o simulador,
  para que a cabeça seja considerada estacionada mesmo quando removida fisicamente da impressora (evita o erro "Toolhead Swapping Anomaly ... detached")
- aumenta `max_temp` da extrusora para `999`
- define `max_power` da extrusora como `0.000001` porque o Klipper rejeita `0`
- define `heater_temp` do ventilador correspondente de resfriamento do bico como `999`
- define `fan_speed` do ventilador correspondente de resfriamento do bico como `0`
- altera a última entrada `stepped_temp_table` de `260, 0.9` para `260, 0`

Mapeamento das cabeças de impressão:

- Cabeça de impressão 1 -> `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Cabeça de impressão 2 -> `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Cabeça de impressão 3 -> `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Cabeça de impressão 4 -> `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Consulte [Simulador de MCU da cabeça de impressão](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) para saber como o simulador funciona.

## Nota de implementação {#implementation-note}

Inferência a partir do guia oficial e do `printer.cfg` original da U1:

- O guia oficial diz para alterar o sufixo do pino do sensor de temperatura para `PC5`.
- As configurações originais da U1 usam nomes de pinos de MCU por cabeça de impressão (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Portanto, este firmware implementa o remapeamento como `e0:PC5`, `e1:PC5`,
  `e2:PC5` ou `e3:PC5` para a cabeça selecionada.

A substituição ativa é instalada em:

```text
/oem/printer_data/config/extended/klipper/
```

Padrão de nome de arquivo:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Apenas uma substituição fica ativa por cabeça de impressão por vez — alternar entre **Desviar termistor** e **Desviar MCU (desconectado)** remove o arquivo marcador da outra substituição. Cabeças diferentes podem ter desvios diferentes ativados ao mesmo tempo.
