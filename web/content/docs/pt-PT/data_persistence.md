---
title: "Persistência de dados"
---

# Persistência de dados {#data-persistence}

Por predefinição, o firmware Snapmaker repõe todas as alterações ao sistema ao reiniciar, por motivos de estabilidade.

## Regras de dispositivos USB {#usb-device-rules}

Para um concentrador USB ou adaptador série, mantenha a persistência do sistema e o modo de diagnóstico do ecrã tátil desativados. Crie `/oem/printer_data/config/extended/udev.d/` e guarde aí um ficheiro de texto simples terminado em `.rules`. Use uma ou ambas as linhas abaixo. Substitua `2148` e `7022` pelos ID de fabricante e produto do concentrador, com quatro dígitos hexadecimais minúsculos.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

A primeira linha desativa a suspensão automática dos dispositivos USB correspondentes. A segunda concede ao grupo `lava` acesso de leitura e escrita às portas série USB. Mantenha exatamente os espaços, a ordem dos campos e as aspas. São permitidas linhas vazias e comentários começados por `#`. Use até 16 ficheiros normais de 4096 bytes cada e 16 regras distintas no total. Ligações, comandos executáveis e outras regras fazem com que todo o conjunto seja ignorado.

Ative **Definições > Ajustes > Regras de dispositivos USB** no Firmware Config com a impressora inativa e reinicie. A definição começa desativada. A ativação verifica os ficheiros e define `/oem/.persist_udev`. Cada arranque volta a verificá-los antes de o Klipper iniciar e escreve as regras em `/run/udev/rules.d/`. As alterações e a desativação entram em vigor ao reiniciar. A recuperação USB e as ações de reposição para resolução de problemas removem o indicador.

## Ativar persistência do sistema {#enable-system-persistence}

Para conservar alterações ao nível do sistema em `/etc` (palavras-passe SSH, chaves autorizadas, etc.):

```bash
touch /oem/.debug
```

Para restaurar o estado original do sistema:

```bash
rm /oem/.debug
reboot
```

## Dados da impressora {#printer-data}

O diretório `/home/lava/printer_data` é sempre persistente, independentemente de `/oem/.debug`.

## Chaves SSH {#ssh-keys}

As chaves SSH persistem após reinícios e atualizações de firmware, independentemente de `/oem/.debug`:

- `/oem/dropbear/` contém as chaves autorizadas do `root` e a chave de anfitrião ed25519. Só o `root` o pode abrir
- `/oem/printer_data/dropbear/authorized_keys_lava` contém as chaves autorizadas do `lava`

As versões anteriores guardavam todas em `/oem/printer_data/dropbear/`. As chaves do `root` e a chave de anfitrião são movidas para `/oem/dropbear/` uma única vez, no primeiro arranque do SSH após a atualização. Consulte [Acesso SSH](ssh_access.md#authorized-keys).

## Atualizações de firmware {#firmware-upgrades}

**As atualizações de firmware limpam a sobreposição do sistema e eliminam `/oem/.debug`.**

Após atualizar, pode voltar a ativar a persistência, se necessário:

```bash
touch /oem/.debug
```
