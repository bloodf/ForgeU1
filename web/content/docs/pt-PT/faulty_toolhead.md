---
title: "Contornar cabeça de impressão avariada"
---

# Contornar cabeça de impressão avariada {#faulty-toolhead-bypass}

Este firmware adiciona duas opções de recuperação do Firmware Config para impressoras Snapmaker U1 com uma cabeça de impressão danificada:

- **Contornar termístor**: para o erro `0003-0523-0000-0002`, quando o MCU de uma cabeça de impressão
  está operacional e comunica por USB, mas o termístor está avariado. Baseado no guia oficial da Snapmaker: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **Contornar MCU (desligado)**: para quando o próprio MCU de uma cabeça de impressão está avariado ou
  o respetivo cabo USB está totalmente desligado, impedindo o Klipper de comunicar com ele. O Klipper original considera isto fatal para toda a impressora — sem este desvio, uma placa de cabeça de impressão avariada impede o funcionamento das quatro. Redireciona `[mcu]` dessa cabeça de impressão para um simulador de software (consulte [Simulador de MCU da cabeça de impressão](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)) em vez da placa real, para que o Klipper possa arrancar.

## Aviso {#warning}

Ambos os desvios destinam-se apenas a permitir o arranque da impressora e a utilização das restantes cabeças de impressão até que a peça danificada seja substituída ou ligada novamente.

- **Contornar termístor**: não aqueça nem imprima com a cabeça de impressão avariada enquanto
  o desvio estiver ativado.
- **Contornar MCU (desligado)**: o motor passo a passo e o aquecedor da cabeça de impressão ficam
  totalmente inativos enquanto este desvio estiver ativado — não pode mover-se, extrudir nem aquecer, não se limitando a "não aquecer com ela". **Antes de ativar, coloque a cabeça de impressão na respetiva estação ou retire-a da impressora. Com este desvio, o Klipper considera-a sempre estacionada.**
- Desative novamente o desvio após concluir a reparação.

## Configurar {#configure}

1. Ative o modo avançado no ecrã da impressora.
2. Abra `http://<printer-ip>/firmware-config/`.
3. Aceda a **Definições -> Resolução de problemas**.
4. Use a linha de cada cabeça de impressão afetada:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` ou `Faulty Toolhead 4`.
5. Altere essa linha de **Normal** para **Contornar termístor** (MCU operacional,
   termístor avariado) ou **Contornar MCU (desligado)** (MCU avariado ou cabo desligado).
6. O Firmware Config reinicia automaticamente o simulador da cabeça de impressão (se aplicável) e
   o Klipper.

Para anular após substituir a peça avariada, volte a definir a linha de cada cabeça de impressão afetada como **Normal**.

## O que altera Contornar termístor {#what-bypass-thermistor-changes}

Para a cabeça de impressão selecionada, a substituição:

- remapeia a temperatura da extrusora `sensor_pin` para `PC5`
- aumenta `max_temp` da extrusora para `999`
- define `max_power` da extrusora como `0.000001` porque o Klipper rejeita `0`
- define `heater_temp` da ventoinha de arrefecimento do bico correspondente como `999`
- define `fan_speed` da ventoinha de arrefecimento do bico correspondente como `0`
- altera a última entrada `stepped_temp_table` de `260, 0.9` para `260, 0`

Mapeamento das cabeças de impressão:

- Cabeça de impressão 1 -> `[extruder]` e `[heater_fan e0_nozzle_fan]`
- Cabeça de impressão 2 -> `[extruder1]` e `[heater_fan e1_nozzle_fan]`
- Cabeça de impressão 3 -> `[extruder2]` e `[heater_fan e2_nozzle_fan]`
- Cabeça de impressão 4 -> `[extruder3]` e `[heater_fan e3_nozzle_fan]`

## O que altera Contornar MCU (desligado) {#what-bypass-mcu-disconnected-changes}

Para a cabeça de impressão selecionada, a substituição:

- redireciona `serial` de `[mcu eN]` para um processo simulador de MCU fictício
  em vez do dispositivo série USB físico (em falta)
- redireciona `pin` do sensor da estação de `[park_detector extruderN]` para o simulador,
  pelo que a cabeça de impressão é lida como estacionada mesmo quando fisicamente removida da impressora (evita o erro "Toolhead Swapping Anomaly ... detached")
- aumenta `max_temp` da extrusora para `999`
- define `max_power` da extrusora como `0.000001` porque o Klipper rejeita `0`
- define `heater_temp` da ventoinha de arrefecimento do bico correspondente como `999`
- define `fan_speed` da ventoinha de arrefecimento do bico correspondente como `0`
- altera a última entrada `stepped_temp_table` de `260, 0.9` para `260, 0`

Mapeamento das cabeças de impressão:

- Cabeça de impressão 1 -> `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Cabeça de impressão 2 -> `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Cabeça de impressão 3 -> `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Cabeça de impressão 4 -> `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Consulte [Simulador de MCU da cabeça de impressão](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) para saber como funciona o simulador.

## Nota de implementação {#implementation-note}

Inferência a partir do guia oficial e de `printer.cfg` original da U1:

- O guia oficial indica que o sufixo do pino do sensor de temperatura deve ser alterado para `PC5`.
- As configurações originais da U1 usam nomes de pinos MCU por cabeça de impressão (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Assim, este firmware implementa o remapeamento como `e0:PC5`, `e1:PC5`,
  `e2:PC5` ou `e3:PC5` para a cabeça de impressão selecionada.

A substituição ativa é instalada em:

```text
/oem/printer_data/config/extended/klipper/
```

Padrão de nome de ficheiro:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Apenas uma substituição está ativa por cabeça de impressão de cada vez — alternar entre **Contornar termístor** e **Contornar MCU (desligado)** remove o ficheiro marcador da outra substituição. Diferentes cabeças de impressão podem ter diferentes desvios ativados em simultâneo.
