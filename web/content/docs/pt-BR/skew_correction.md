---
title: "Correção de inclinação"
---

# Correção de inclinação {#skew-correction}

A compilação do Klipper para U1 inclui o módulo `skew_correction` do Klipper (`klippy/extras/skew_correction.py` em [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Com o firmware estendido, você pode ativá-lo em `extended/klipper/` e carregá-lo no início de cada impressão com um [hook de impressão](klipper_hooks.md).

## Medir {#measure}

Crie `extended/klipper/skew_correction.cfg` com apenas esta linha e reinicie o Klipper:

```cfg
[skew_correction]
```

Isso carrega o módulo sem correção e adiciona os comandos de inclinação. Imprima um quadrado de calibração de inclinação e meça as diagonais `AC` e `BD` e o lado `AD` com um paquímetro, conforme descrito no [guia de correção de inclinação](https://www.klipper3d.org/Skew_Correction.html) do Klipper. Em seguida, execute isto no console com suas medidas em mm:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Ele exibe a inclinação em radianos e graus e não altera nada.

## Configurar {#configure}

Adicione um perfil com o valor em radianos em `xy_skew` e os hooks ao mesmo arquivo:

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

Reinicie o Klipper. A correção fica ativa do fim de `PRINT_START` até o início de `PRINT_END` ou `CANCEL_PRINT`. Execute `GET_CURRENT_SKEW` durante uma impressão para verificá-la.

## Observações {#notes}

- Use `SKEW_PROFILE LOAD` no hook, não `SET_SKEW XY=...`. No módulo U1, `SET_SKEW XY=...` não redefine a posição `gcode_move`, então o próximo movimento que não especificar tanto `X` quanto `Y` pode deslocar a cabeça em X. `SKEW_PROFILE LOAD` e `SET_SKEW CLEAR=1` redefinem essa posição
- As trocas de ferramenta em `extruder.py` movem a cabeça com `toolhead.manual_move`, que ignora as transformações `gcode_move`, portanto esses movimentos não são corrigidos
- Em caso de erro de impressão, `[virtual_sdcard]` executa `CANCEL_PRINT` (`on_error_gcode` em `fluidd.cfg`), portanto o hook de cancelamento limpa a correção. Uma impressão pausada a mantém
- Para medir novamente, remova a macro `_PRINT_START_SKEW`, reinicie o Klipper e imprima o quadrado

## Veja também {#see-also}

- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md)
- [Hooks de impressão do Klipper](klipper_hooks.md)
