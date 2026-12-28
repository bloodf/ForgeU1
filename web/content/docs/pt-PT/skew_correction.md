---
title: "Correção de esquadria"
---

# Correção de esquadria {#skew-correction}

A versão do Klipper para U1 inclui o módulo `skew_correction` do Klipper (`klippy/extras/skew_correction.py` em [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Com o firmware alargado pode ativá-lo a partir de `extended/klipper/` e carregá-lo no início de cada impressão com um [hook de impressão](klipper_hooks.md).

## Medir {#measure}

Crie `extended/klipper/skew_correction.cfg` apenas com esta linha e reinicie o Klipper:

```cfg
[skew_correction]
```

Isto carrega o módulo sem correção e adiciona os comandos de esquadria. Imprima um quadrado de calibração de esquadria e meça as diagonais `AC` e `BD` e o lado `AD` com um paquímetro, conforme descrito no [guia de correção de esquadria](https://www.klipper3d.org/Skew_Correction.html) do Klipper. Em seguida, execute isto na consola com as suas medidas em mm:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Apresenta a inclinação em radianos e graus e não altera nada.

## Configurar {#configure}

Adicione um perfil com o valor em radianos em `xy_skew` e os hooks ao mesmo ficheiro:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Reinicie o Klipper. A correção está ativa desde o fim de `PRINT_START` até ao início de `PRINT_END` ou `CANCEL_PRINT`. Execute `GET_CURRENT_SKEW` durante uma impressão para a verificar.

## Notas {#notes}

- Use `SKEW_PROFILE LOAD` no hook, não `SET_SKEW XY=...`. No módulo U1, `SET_SKEW XY=...` não repõe a posição `gcode_move`, pelo que o movimento seguinte que não indique ambos `X` e `Y` pode deslocar a cabeça em X. `SKEW_PROFILE LOAD` e `SET_SKEW CLEAR=1` repõem-na
- As trocas de ferramenta em `extruder.py` movem a cabeça com `toolhead.manual_move`, que ignora as transformações `gcode_move`, pelo que esses movimentos não são corrigidos
- Num erro de impressão, `[virtual_sdcard]` executa `CANCEL_PRINT` (`on_error_gcode` em `fluidd.cfg`), pelo que o hook de cancelamento limpa a correção. Uma impressão em pausa mantém-na
- Para medir novamente, remova a macro `_PRINT_START_SKEW`, reinicie o Klipper e imprima o quadrado

## Consulte também {#see-also}

- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md)
- [Hooks de impressão do Klipper](klipper_hooks.md)
