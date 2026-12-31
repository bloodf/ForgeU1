---
title: "Mudar de cabeça durante a impressão"
---

# Mudar de cabeça durante a impressão {#switch-print-toolhead}

O `SWITCH_PRINT_EXTRUDER` passa manualmente uma impressão em curso para outra cabeça de impressão, por exemplo para terminar uma impressão em PETG branco com uma segunda bobina de PETG branco antes de a primeira acabar.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Envie o comando a partir da consola do Fluidd ou Mainsail enquanto a impressão está em curso ou em pausa. O comando:

1. Coloca a impressão em pausa se estiver em curso. A pausa estaciona a cabeça como uma pausa normal.
2. Passa a temperatura da cabeça antiga para a nova e desliga a antiga.
3. Atribui à nova cabeça todas as cores que a antiga imprimia, durante o resto da impressão.
4. Retoma como o reabastecimento automático de origem faz após o fim do filamento: muda de cabeça, carrega e purga o filamento, limpa o bico e continua.

Usa os mesmos passos do reabastecimento automático de origem (`INNER_AUTO_REPLENISH_FILAMENT`), com a cabeça indicada em vez de escolhida por filamento e cor.

## Parâmetros {#parameters}

| Parâmetro | Descrição |
|-----------|-------------|
| `EXTRUDER` | A cabeça na qual continuar, de `0` a `3` (T1 a T4 no ecrã) |
| `FORCE` | `1` permite uma cabeça com tipo ou subtipo de filamento diferente ou não definido. A nova cabeça recebe na mesma a temperatura da antiga |

## Quando o comando recusa {#when-it-refuses}

O comando não altera nada e comunica um erro quando:

- não há nenhuma impressão em curso, ou a impressão está a terminar
- há filamento a ser carregado ou descarregado
- a cabeça é a que já está a imprimir
- a cabeça tem outro diâmetro ou tipo de bico
- a cabeça não tem filamento, ou o filamento não está carregado
- o tipo ou subtipo de filamento é diferente ou não está definido, e não é indicado `FORCE=1`
- o comando é enviado a partir de um ficheiro G-code em vez da consola
- a impressão não entra em pausa, por exemplo dentro de um objeto excluído
