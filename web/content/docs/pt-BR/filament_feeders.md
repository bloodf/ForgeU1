---
title: "Alimentadores de filamento"
---

# Alimentadores de filamento {#filament-feeders}

Seleciona a configuração de alimentadores de filamento usada pela U1. A principal diferença entre configurações é o **comprimento de pré-carregamento**: a distância que os alimentadores empurram o filamento em direção à ferramenta quando ele é inserido. O valor original é 950 mm, adequado aos alimentadores integrados da U1. Configurações que colocam os alimentadores mais longe da ferramenta precisam de um pré-carregamento maior, caso contrário o filamento para antes de alcançá-la.

Para permitir caminhos mais longos, o limite superior de `preload_length` em `klippy/extras/filament_feed.py` aumenta de 1500 mm para 2500 mm. Isso é sempre aplicado. O padrão original de 950 mm não muda, portanto não há efeito até que um valor maior seja configurado.

## Configuração {#configuration}

Selecione a configuração de alimentadores na interface web Firmware Config em **Componentes Snapmaker → Alimentadores de filamento**:

| Opção | Comprimento de pré-carregamento | Uso |
|---|---|---|
| Padrão | 950 mm (original) | Posição dos alimentadores integrados da U1 |
| BIQU PopStation mini | 2000 mm | Alimentadores instalados em uma [BIQU PopStation mini](#biqu-popstation-mini) |

Selecionar uma opção diferente de **Padrão** cria um link para um arquivo de configuração em `extended/klipper/` que substitui `preload_length` para `[filament_feed left]` e `[filament_feed right]`, e então reinicia o Klipper. `printer.cfg` não é modificado. Se você retornar a um firmware sem esse recurso, o link será removido automaticamente na próxima inicialização.

> **Selecione uma opção diferente da padrão somente com o hardware correspondente instalado.**
> Com os alimentadores na posição original, um pré-carregamento maior pode empurrar o filamento com força
> contra a ferramenta.

## BIQU PopStation mini {#biqu-popstation-mini}

A [BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) é uma estação de armazenamento e alimentação de filamento que fica sob a U1, com os alimentadores da U1 movidos para a gaveta da estação.

O guia de configuração da BIQU orienta acessar via SSH, `touch /oem/.debug`, aumentar o limite em `filament_feed.py` para 2500 e definir `preload_length: 2000` em `printer.cfg`. Atualizações do firmware original sobrescrevem essas edições. Com o ForgeU1, ignore todas essas etapas e selecione **Componentes Snapmaker → Alimentadores de filamento → BIQU PopStation mini**.

## Comprimento de pré-carregamento personalizado {#custom-preload-length}

Se nenhuma opção servir ao seu percurso de filamento, deixe **Alimentadores de filamento** em **Padrão** e crie seu próprio arquivo em `extended/klipper/` pelo Fluidd/Mainsail (consulte [Inclusões personalizadas do Klipper](klipper_includes.md)):

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

Valores entre 600 e 2500 são aceitos. Reinicie o Klipper após salvar.

## Diagnóstico {#troubleshooting}

**O filamento para antes de chegar à ferramenta:** verifique se **Alimentadores de filamento** corresponde ao seu hardware. Se usar um arquivo personalizado, verifique se ele está em `extended/klipper/` e tem extensão `.cfg`.

**O Klipper não inicia e apresenta um erro `preload_length`:** o valor está fora de 600–2500 mm.
