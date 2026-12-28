---
title: "Implementação simplificada AFC-Lite"
---

# Implementação simplificada AFC-Lite {#afc-lite-stub-implementation}

**EXPERIMENTAL**: Este recurso é experimental e pode ser removido a qualquer momento sem aviso.

## Visão geral {#overview}

Camada fina de compatibilidade que simula o [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) para ativar painéis AFC no Fluidd/Mainsail. Esta é apenas uma implementação simplificada de relatório de estado e não implementa controle real de hardware AFC.

## Por que existe {#why-this-exists}

Para permitir o gerenciamento de extrusoras da U1 pela interface `Fluidd/Mainsail`.

## O que oferece {#what-it-provides}

**Integração de estado:**

- Endpoints de estado compatíveis com AFC para a interface Fluidd/Mainsail
- Mapeia as 4 extrusoras da U1 para vias AFC (E0-E3)
- Exibe informações de filamento de `print_task_config`
- Janela de início de impressão do Fluidd com seleção de via por ferramenta (o Moonraker informa
  metadados `filament_weights` e `filament_colors`; analise novamente os metadados de arquivos enviados antes da atualização)

**Macros:**

- `CHANGE_TOOL` - envolve `AUTO_FEEDING`
- `LANE_UNLOAD` - envolve `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - envolve `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - envolve `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - envolve `SET_PRINT_EXTRUDER_MAP`

## Limitações {#limitations}

**Sem suporte:**

- Integração com Spoolman (planejada para versão futura)
- Rastreamento de filamento e bancos de dados
- Configuração de via para falta de filamento
- Mapeamento de uma extrusora para várias ferramentas lógicas
- Hardware AFC (hubs, buffers, dispositivos físicos)

**Restrições técnicas:**

- Nenhuma das configurações AFC.cfg se aplica ao AFC-Lite
- Alterar (cor, material etc.) o filamento carregado por RFID via AFC não é suportado e causará um erro
- Alterar o peso não é suportado; o peso é fixado em 1000 g
- Alterar a via para falta de filamento não é suportado
- Todas as operações de filamento usam o `AUTO_FEEDING` nativo da U1
- Apenas relatório de estado, sem controle AFC real

## Ativar/desativar {#enablingdisabling}

> **O AFC Lite e o AFC-Klipper-Add-On completo não podem ser ativados ao
> mesmo tempo.** Ativar o complemento completo primeiro desativa o AFC Lite;
> ativar o AFC Lite enquanto o complemento completo está ativo é recusado —
> desative primeiro o complemento completo.

Ative nas configurações do Fluidd/Mainsail em **Integrações > AFC Lite via Fluidd/Mainsail**, ou manualmente:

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

![Sincronização AFC com Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Remapeamento de ferramentas:**

![Remapeamento de ferramentas AFC](images/afc_tools.gif)

## Veja também {#see-also}

- [Integração com Spoolman](spoolman.md) — consulta automática de carretel, associação de UID de cartão e acompanhamento do carretel ativo pelo componente SpoolLink
