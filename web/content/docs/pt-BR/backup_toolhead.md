---
title: "Cabeça reserva"
---

# Cabeça reserva {#backup-toolhead}

Continua uma impressão em outra cabeça quando um carretel travar ou acabar.

O firmware original só troca sozinho quando um carretel acaba, e apenas para um filamento compatível. Quando um carretel enrosca, ele pausa e espera. Este recurso cobre também o carretel enroscado e permite escolher uma reserva de outra cor ou marca.

Ele vem desativado por padrão.

## Configuração {#setup}

1. Na tela sensível ao toque, ative **Auto-Refill** e **Air Printing Detection**
2. Carregue um carretel reserva e defina o filamento dele na tela sensível ao toque
3. No Firmware Config, abra **Snapmaker Components → Backup Toolhead** e selecione um modo

![Backup Toolhead nas configurações do Firmware Config](images/backup_toolhead_setting.png)

| Modo | O que faz |
|---|---|
| Disabled | Comportamento original |
| Automatic | Troca para uma cabeça com a mesma marca, tipo e subtipo. A mesma cor tem preferência. Outra cor só é usada se a configuração de recarga automática original permitir |
| Touchscreen | Como acima, e pede uma reserva na tela sensível ao toque quando não há um carretel idêntico |

## Escolha na tela sensível ao toque {#choosing-on-the-touchscreen}

O número no círculo é o número da cabeça, e a cor é a do filamento carregado nela. O texto aparece no idioma selecionado na tela.

![Duas cabeças estão imprimindo, e uma reserva está selecionada para cada uma](images/backup_toolhead_start.png)

- **Quando uma impressão começa**, cada linha mostra uma cabeça que imprime e as que podem assumir no lugar dela. Se uma já estiver marcada, é ela que assume sem nenhum toque: a recarga automática original a escolheria. Toque para confirmá-la ou escolher outra. A impressão não espera a resposta, e a pergunta se fecha depois de um minuto. Ela não é feita para uma cabeça que tenha um carretel idêntico carregado como reserva
- **Quando você pausa uma impressão**, as outras cabeças são oferecidas por 20 segundos. Toque em uma para continuar com ela, ou espere para manter a impressão pausada. A nova cabeça também assume a reserva que você escolheu no início

  ![A impressão está pausada, o branco na cabeça 2 está selecionado](images/backup_toolhead_pause.png)

- **Quando um carretel para e nenhuma reserva é conhecida**, a impressão é pausada e a pergunta fica aberta por 10 minutos
- **Durante uma troca**, a tela mostra qual cabeça assume. Toque para fechar

  ![A cabeça 2 parou, trocando para a cabeça 4](images/backup_toolhead_switch.png)

A reserva precisa do mesmo tipo de filamento (por exemplo, PLA e PLA) e do mesmo bico. A escolha vale apenas para a impressão atual.

A interface original da tela é parada enquanto a pergunta é exibida e continua depois. Os arquivos dela não são alterados. A pergunta não está disponível com o [HelixScreen](helixscreen.md); nele, o recurso funciona como no modo automático.

## Bom saber {#good-to-know}

> As cabeças começam a se mover sozinhas depois da pausa. Mantenha as mãos fora da impressora.

- Um carretel enroscado pode deixar uma marca na impressão. A impressora percebe depois de cerca de 6 mm de filamento, então as últimas linhas antes da troca podem ficar finas ou ter uma falha
- Uma cabeça que parou não é usada de novo como reserva na mesma impressão
- A mensagem de filamento enroscado pode continuar na tela enquanto a impressão prossegue

## Com `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

O [`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) move uma impressão para outra cabeça pelo console. Os dois podem ser usados juntos:

- A pausa feita pelo comando não abre a pergunta na tela
- Se o comando for enviado enquanto uma pergunta está aberta, um toque não troca mais a cabeça depois que o comando começou
- A reserva escolhida no início fica com a cabeça antiga. Se a nova parar, uma cabeça compatível é usada, ou você é consultado no modo Touchscreen
- O Backup Toolhead só oferece o mesmo tipo de filamento. Para continuar com outro tipo, use o comando com `FORCE=1`

## Como verificar se funciona {#checking-that-it-works}

O log fica em `/var/run/backup-toolhead.log`. Via SSH, este comando trata a cabeça que está imprimindo como enroscada, sem tocar em nenhum carretel:

```bash
/etc/init.d/S99backup-toolhead test
```

A impressora pausa, troca para a reserva e continua.
