---
title: "Cabeça de reserva"
---

# Cabeça de reserva {#backup-toolhead}

Continua uma impressão noutra cabeça quando uma bobina encravar ou acabar.

O firmware original só muda sozinho quando uma bobina acaba, e apenas para um filamento compatível. Quando uma bobina se emaranha, faz uma pausa e espera. Esta funcionalidade abrange também a bobina emaranhada e permite escolher uma reserva de outra cor ou marca.

Está desativada por predefinição.

## Configuração {#setup}

1. No ecrã tátil, ative **Auto-Refill** e **Air Printing Detection**
2. Carregue uma bobina de reserva e defina o respetivo filamento no ecrã tátil
3. No Firmware Config, abra **Snapmaker Components → Backup Toolhead** e selecione um modo

![Backup Toolhead nas definições do Firmware Config](images/backup_toolhead_setting.png)

| Modo | O que faz |
|---|---|
| Disabled | Comportamento original |
| Automatic | Muda para uma cabeça com a mesma marca, tipo e subtipo. A mesma cor tem preferência. Outra cor só é usada se a definição de recarga automática original o permitir |
| Touchscreen | Como acima, e pede uma reserva no ecrã tátil quando não existe uma bobina idêntica |

## Escolha no ecrã tátil {#choosing-on-the-touchscreen}

O número no círculo é o número da cabeça, e a cor é a do filamento carregado nela. O texto aparece no idioma selecionado no ecrã tátil.

![Duas cabeças estão a imprimir, com uma reserva selecionada para cada uma](images/backup_toolhead_start.png)

- **Quando uma impressão começa**, cada linha mostra uma cabeça que imprime e as que a podem substituir. Se uma já estiver marcada, é essa que assume sem qualquer toque: a recarga automática original escolhê-la-ia. Toque para a confirmar ou para escolher outra. A impressão não espera pela resposta, e a pergunta fecha-se ao fim de um minuto. Não é feita para uma cabeça que tenha uma bobina idêntica carregada como reserva
- **Quando coloca uma impressão em pausa**, as outras cabeças são oferecidas durante 20 segundos. Toque numa para continuar com ela, ou aguarde para manter a impressão em pausa. A nova cabeça também herda a reserva que escolheu no início

  ![A impressão está em pausa, o branco na cabeça 2 está selecionado](images/backup_toolhead_pause.png)

- **Quando uma bobina para e não é conhecida nenhuma reserva**, a impressão é colocada em pausa e a pergunta fica aberta durante 10 minutos
- **Durante uma troca**, o ecrã mostra qual a cabeça que assume. Toque para fechar

  ![A cabeça 2 parou, a mudar para a cabeça 4](images/backup_toolhead_switch.png)

A reserva precisa do mesmo tipo de filamento (por exemplo, PLA e PLA) e do mesmo bico. A escolha aplica-se apenas à impressão atual.

A interface tátil original é parada enquanto a pergunta é apresentada e continua depois. Os seus ficheiros não são alterados. A pergunta não está disponível com o [HelixScreen](helixscreen.md); aí, a funcionalidade comporta-se como no modo automático.

## Convém saber {#good-to-know}

> As cabeças começam a mover-se sozinhas depois da pausa. Mantenha as mãos fora da impressora.

- Uma bobina emaranhada pode deixar uma marca na impressão. A impressora deteta-o após cerca de 6 mm de filamento, pelo que as últimas linhas antes da troca podem ficar finas ou ter uma falha
- Uma cabeça que parou não volta a ser usada como reserva na mesma impressão
- A mensagem de filamento emaranhado pode permanecer no ecrã tátil enquanto a impressão continua

## Com `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

O [`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) move uma impressão para outra cabeça a partir da consola. Os dois podem ser usados em conjunto:

- A pausa feita pelo comando não abre a pergunta no ecrã tátil
- Se o comando for enviado enquanto há uma pergunta aberta, um toque deixa de mudar de cabeça depois de o comando ter começado
- A reserva escolhida no início fica com a cabeça antiga. Se a nova parar, é usada uma cabeça compatível, ou é consultado no modo Touchscreen
- O Backup Toolhead só oferece o mesmo tipo de filamento. Para continuar com outro tipo, use o comando com `FORCE=1`

## Verificar que funciona {#checking-that-it-works}

O registo está em `/var/run/backup-toolhead.log`. Por SSH, este comando trata a cabeça que está a imprimir como emaranhada, sem tocar em nenhuma bobina:

```bash
/etc/init.d/S99backup-toolhead test
```

A impressora faz uma pausa, muda para a reserva e continua.
