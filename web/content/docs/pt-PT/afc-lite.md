---
title: "Implementação parcial AFC-Lite"
---

# Implementação parcial AFC-Lite {#afc-lite-stub-implementation}

**EXPERIMENTAL**: Esta funcionalidade é experimental e pode ser removida a qualquer momento sem aviso.

## Visão geral {#overview}

Camada de compatibilidade simples que simula o [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) para ativar painéis AFC no Fluidd/Mainsail. É apenas uma implementação parcial de comunicação de estado e não implementa controlo real do hardware AFC.

## Motivo {#why-this-exists}

Permitir gerir os extrusores da U1 através da interface `Fluidd/Mainsail`.

## Funcionalidades {#what-it-provides}

**Integração de estado:**

- Endpoints de estado compatíveis com AFC para a interface Fluidd/Mainsail
- Associa os 4 extrusores da U1 a vias AFC (E0-E3)
- Apresenta informações do filamento de `print_task_config`
- Caixa de início de impressão do Fluidd com seleção de via por ferramenta (o Moonraker comunica
  metadados `filament_weights` e `filament_colors`; volte a analisar os metadados de ficheiros carregados antes da atualização)

**Macros:**

- `CHANGE_TOOL` - envolve `AUTO_FEEDING`
- `LANE_UNLOAD` - envolve `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - envolve `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - envolve `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - envolve `SET_PRINT_EXTRUDER_MAP`

## Limitações {#limitations}

**Não suportado:**

- Integração Spoolman (prevista para uma versão futura)
- Acompanhamento de filamento e bases de dados
- Configuração de via para falta de filamento
- Associação de um único extrusor a várias ferramentas lógicas
- Hardware AFC (hubs, buffers, dispositivos físicos)

**Restrições técnicas:**

- Nenhuma das definições de configuração AFC.cfg se aplica ao AFC-Lite
- Alterar o filamento carregado por RFID (cor, material, etc.) através do AFC não é suportado e causará um erro
- Alterar o peso não é suportado; o peso está fixo em 1000 g
- Alterar a via para falta de filamento não é suportado
- Todas as operações de filamento usam o `AUTO_FEEDING` nativo da U1
- Apenas comunicação de estado, sem controlo real do AFC

## Ativar/desativar {#enablingdisabling}

> **O AFC Lite e o AFC-Klipper-Add-On completo não podem estar ativos ao
> mesmo tempo.** Ativar o complemento completo desliga primeiro o AFC Lite;
> ativar o AFC Lite enquanto o complemento completo está ativo é recusado —
> desative primeiro o complemento completo.

Ative nas definições Fluidd/Mainsail em **Integrations > AFC Lite via Fluidd/Mainsail**, ou manualmente:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Para desativar:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Exemplos {#examples}

**Sincronização com Snapmaker Orca:**

![Sincronização AFC Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Reassociação de ferramentas:**

![Reassociação de ferramentas AFC](images/afc_tools.gif)

## Consulte também {#see-also}

- [Integração Spoolman](spoolman.md) — procura automática de bobinas, associação de UID de cartões e acompanhamento da bobina ativa através do componente SpoolLink
