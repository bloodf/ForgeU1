---
title: "Trocar de cabeça durante a impressão"
---

# Trocar de cabeça durante a impressão {#switch-print-toolhead}

O `SWITCH_PRINT_EXTRUDER` passa manualmente uma impressão em andamento para outra cabeça de impressão, por exemplo para terminar uma impressão em PETG branco com um segundo carretel de PETG branco antes que o primeiro acabe.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Envie o comando pelo console do Fluidd ou Mainsail enquanto a impressão está em andamento ou pausada. O comando:

1. Pausa a impressão se ela estiver em andamento. A pausa estaciona a cabeça como uma pausa normal.
2. Passa a temperatura da cabeça antiga para a nova e desliga a antiga.
3. Mapeia para a nova cabeça todas as cores que a antiga imprimia, pelo restante da impressão.
4. Retoma como a recarga automática original faz após o fim do filamento: troca de cabeça, carrega e purga o filamento, limpa o bico e continua.

Ele usa as mesmas etapas da recarga automática original (`INNER_AUTO_REPLENISH_FILAMENT`), com a cabeça informada em vez de escolhida por filamento e cor.

## Parâmetros {#parameters}

| Parâmetro | Descrição |
|-----------|-------------|
| `EXTRUDER` | A cabeça na qual continuar, de `0` a `3` (T1 a T4 na tela) |
| `FORCE` | `1` permite uma cabeça com tipo ou subtipo de filamento diferente ou não definido. A nova cabeça ainda recebe a temperatura da antiga |

## Quando o comando recusa {#when-it-refuses}

O comando não altera nada e informa um erro quando:

- não há impressão em andamento, ou a impressão está terminando
- há filamento sendo carregado ou descarregado
- a cabeça é a que já está imprimindo
- a cabeça tem outro diâmetro ou tipo de bico
- a cabeça não tem filamento, ou o filamento dela não está carregado
- o tipo ou subtipo de filamento é diferente ou não está definido, e `FORCE=1` não foi informado
- o comando é enviado por um arquivo G-code em vez do console
- a impressão não pausa, por exemplo dentro de um objeto excluído
