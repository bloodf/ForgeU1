---
title: "Inclusões personalizadas do Klipper e Moonraker"
---

# Inclusões personalizadas do Klipper e Moonraker {#klipper-and-moonraker-custom-includes}


Adicione ficheiros de configuração personalizados do Klipper e Moonraker através da interface web Fluidd/Mainsail.

Os ficheiros de configuração são incluídos automaticamente a partir de:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Utilização {#usage}

1. Abra o Fluidd ou o Mainsail (`http://<printer-ip>`)
2. Aceda ao separador **Configuration**
3. Aceda à pasta **extended/klipper/** ou **extended/moonraker/**
4. Crie ficheiros `.cfg` com a sua configuração personalizada
5. Reinicie o respetivo serviço após efetuar alterações

### Exemplo: macro Klipper personalizada {#example-custom-klipper-macro}

Crie `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Para exemplos de configuração de câmaras, consulte [Suporte de câmaras](camera_support.md#configuration).

## Notas importantes {#important-notes}

- Todos os ficheiros `.cfg` em `extended/klipper/` e `extended/moonraker/` são incluídos automaticamente
- Os ficheiros de configuração persistem após reinícios
- Não altere nem remova os ficheiros de marcador `00_keep.cfg`
- Uma configuração inválida impede o arranque do Klipper/Moonraker
- Teste cuidadosamente as alterações antes de imprimir

## Recuperação da configuração {#configuration-recovery}

Se uma configuração inválida avariar o Moonraker (a impressora não se liga ao Wi-Fi), consulte [Configuração do firmware - Recuperação e reposição](firmware_config.md#recovery--reset) para obter instruções de recuperação.

## Consulte também {#see-also}

- [Hooks de impressão do Klipper](klipper_hooks.md) - Reaja aos eventos `PRINT_START`, `PRINT_END` e `CANCEL_PRINT` a partir das suas inclusões personalizadas
