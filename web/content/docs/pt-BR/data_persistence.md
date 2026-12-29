---
title: "Persistência de dados"
---

# Persistência de dados {#data-persistence}

Por padrão, o firmware Snapmaker redefine todas as alterações do sistema ao reiniciar para garantir estabilidade.

## Regras de dispositivos USB {#usb-device-rules}

Para um hub USB ou adaptador serial, mantenha a persistência do sistema e o modo de depuração da tela sensível ao toque desativados. Crie `/oem/printer_data/config/extended/udev.d/` e salve ali um arquivo de texto simples terminado em `.rules`. Use uma ou ambas as linhas abaixo. Substitua `2148` e `7022` pelos IDs de fabricante e produto do hub em hexadecimal minúsculo de quatro dígitos.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

A primeira linha desativa a suspensão automática para dispositivos USB correspondentes. A segunda concede ao grupo `lava` acesso de leitura e gravação às portas seriais USB. Mantenha espaçamento, ordem dos campos e aspas exatos. Linhas em branco e comentários iniciados por `#` são permitidos. Use até 16 arquivos comuns de 4096 bytes cada e 16 regras distintas no total. Links, comandos executáveis e outras regras fazem todo o conjunto ser ignorado.

Ative **Configurações > Ajustes > Regras de dispositivos USB** no Firmware Config enquanto a impressora estiver ociosa e reinicie. A configuração começa desativada. Ativá-la verifica os arquivos e define `/oem/.persist_udev`. Cada inicialização verifica-os novamente antes de o Klipper iniciar e grava as regras em `/run/udev/rules.d/`. Alterações e desativação entram em vigor ao reiniciar. A recuperação por USB e as ações de redefinição de diagnóstico removem o sinalizador.

## Ativar persistência do sistema {#enable-system-persistence}

Para manter alterações no nível do sistema em `/etc` (senhas SSH, chaves autorizadas etc.):

```bash
touch /oem/.debug
```

Para restaurar o estado original do sistema:

```bash
rm /oem/.debug
reboot
```

## Dados da impressora {#printer-data}

O diretório `/home/lava/printer_data` sempre persiste, independentemente de `/oem/.debug`.

## Chaves SSH {#ssh-keys}

As chaves SSH persistem entre reinicializações e atualizações de firmware, independentemente de `/oem/.debug`:

- `/oem/dropbear/` contém as chaves autorizadas de `root` e a chave ed25519 do host. Somente `root` pode abri-lo
- `/oem/printer_data/dropbear/authorized_keys_lava` contém as chaves autorizadas de `lava`

Versões anteriores armazenavam todas em `/oem/printer_data/dropbear/`. As chaves de `root` e a chave do host são movidas para `/oem/dropbear/` uma única vez, na primeira inicialização do SSH após a atualização. Consulte [Acesso SSH](ssh_access.md#authorized-keys).

## Atualizações de firmware {#firmware-upgrades}

**Atualizações de firmware limpam a sobreposição do sistema e excluem `/oem/.debug`.**

Após atualizar, você pode reativar a persistência se necessário:

```bash
touch /oem/.debug
```
