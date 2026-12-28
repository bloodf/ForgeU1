---
title: "Alimentadores de filamento"
---

# Alimentadores de filamento {#filament-feeders}

Seleciona a configuração de alimentadores de filamento usada pela U1. A principal diferença entre configurações é o **comprimento de pré-carregamento**: a distância a que os alimentadores empurram o filamento em direção à cabeça de ferramenta quando é inserido. O valor original é 950 mm, adequado aos alimentadores integrados da U1. Configurações que afastem os alimentadores da cabeça precisam de um pré-carregamento mais longo, caso contrário o filamento para antes de chegar à cabeça.

Para suportar percursos mais longos, o limite superior de `preload_length` em `klippy/extras/filament_feed.py` é aumentado de 1500 mm para 2500 mm. Isto é sempre aplicado. A predefinição original de 950 mm mantém-se, pelo que não há efeito até ser configurado um valor maior.

## Configuração {#configuration}

Selecione a configuração dos alimentadores na interface web Firmware Config em **Snapmaker Components → Filament Feeders**:

| Opção | Comprimento de pré-carregamento | Utilização |
|---|---|---|
| Default | 950 mm (original) | Posição dos alimentadores integrados da U1 |
| BIQU PopStation mini | 2000 mm | Alimentadores instalados numa [BIQU PopStation mini](#biqu-popstation-mini) |

Selecionar uma opção diferente de **Default** associa um ficheiro de configuração em `extended/klipper/` que substitui `preload_length` para `[filament_feed left]` e `[filament_feed right]`, e reinicia o Klipper. `printer.cfg` não é alterado. Se regressar a uma versão de firmware sem esta funcionalidade, a ligação é removida automaticamente no arranque seguinte.

> **Selecione uma opção diferente da predefinição apenas com o hardware correspondente instalado.**
> Com os alimentadores na posição original, um pré-carregamento mais longo pode empurrar o filamento com força
> contra a cabeça de ferramenta.

## BIQU PopStation mini {#biqu-popstation-mini}

A [BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) é uma estação de armazenamento e alimentação de filamento colocada sob a U1, com os alimentadores da U1 transferidos para a gaveta da estação.

O guia de configuração da BIQU indica que deve aceder por SSH, executar `touch /oem/.debug`, aumentar o limite em `filament_feed.py` para 2500 e definir `preload_length: 2000` em `printer.cfg`. As atualizações do firmware original substituem estas alterações. Com ForgeU1, ignore esses passos e selecione antes **Snapmaker Components → Filament Feeders → BIQU PopStation mini**.

## Comprimento de pré-carregamento personalizado {#custom-preload-length}

Se nenhuma opção se adequar ao percurso do filamento, deixe **Filament Feeders** em **Default** e crie o seu ficheiro em `extended/klipper/` através do Fluidd/Mainsail (consulte [Inclusões personalizadas do Klipper](klipper_includes.md)):

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

São aceites valores entre 600 e 2500. Reinicie o Klipper depois de guardar.

## Resolução de problemas {#troubleshooting}

**O filamento para antes de chegar à cabeça de ferramenta:** verifique se **Filament Feeders** corresponde ao hardware. Se usar um ficheiro personalizado, verifique se está em `extended/klipper/` e tem a extensão `.cfg`.

**O Klipper não arranca com um erro `preload_length`:** o valor está fora do intervalo de 600–2500 mm.
