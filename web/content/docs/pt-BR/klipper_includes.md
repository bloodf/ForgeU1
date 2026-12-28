---
title: "Inclusões personalizadas do Klipper e Moonraker"
---

# Inclusões personalizadas do Klipper e Moonraker {#klipper-and-moonraker-custom-includes}


Adicione arquivos de configuração personalizados do Klipper e Moonraker pela interface web Fluidd/Mainsail.

Os arquivos de configuração são incluídos automaticamente de:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Uso {#usage}

1. Abra o Fluidd ou Mainsail (`http://<printer-ip>`)
2. Acesse a aba **Configuração**
3. Acesse a pasta **extended/klipper/** ou **extended/moonraker/**
4. Crie arquivos `.cfg` com sua configuração personalizada
5. Reinicie o respectivo serviço após fazer alterações

### Exemplo: macro personalizada do Klipper {#example-custom-klipper-macro}

Crie `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Para exemplos de configuração de câmera, consulte [Suporte a câmeras](camera_support.md#configuration).

## Observações importantes {#important-notes}

- Todos os arquivos `.cfg` em `extended/klipper/` e `extended/moonraker/` são incluídos automaticamente
- Os arquivos de configuração persistem após reinicializações
- Não modifique nem remova os arquivos de espaço reservado `00_keep.cfg`
- Uma configuração inválida impedirá a inicialização do Klipper/Moonraker
- Teste as alterações com cuidado antes de imprimir

## Recuperação da configuração {#configuration-recovery}

Se uma configuração inválida quebrar o Moonraker (a impressora não se conecta ao Wi-Fi), consulte [Firmware Configuration - Recuperação e redefinição](firmware_config.md#recovery--reset) para obter instruções de recuperação.

## Veja também {#see-also}

- [Hooks de impressão do Klipper](klipper_hooks.md) - Responda aos eventos `PRINT_START`, `PRINT_END` e `CANCEL_PRINT` nas suas inclusões personalizadas
