---
title: "Acesso SSH"
---

# Acesso SSH {#ssh-access}

A partir da v1.2.0, o acesso SSH é suportado nativamente pela interface da impressora.

Acesse `Settings` > `Maintenance` > `Root Access` > Agree (role para baixo para aceitar) > `Open`.

Ative ou desative SSH pela interface web da impressora:

1. Abra `http://<printer-ip>/firmware-config/` em um navegador.
2. Role até a seção de acesso SSH e escolha uma das opções:
   - `Enabled` - login por senha e chave pública
   - `Enabled (Public key only)` - somente login por chave pública, login por senha desativado
   - `Disabled`

## Ativar SSH por USB {#enabling-ssh-via-usb}

Se a configuração inicial não puder terminar ou você não conseguir acessar a tela sensível ao toque ou a interface web — por exemplo, após usar `extended-recover.txt` ou `full-recover.txt`, que redefinem `[remote_access]` `ssh` para `false` — você pode ativar SSH na inicialização com uma unidade USB FAT32:

1. Crie um arquivo vazio chamado `enable-ssh.txt` em uma unidade USB FAT32
   (`enable-ssh.txt.txt` também é reconhecido no Windows com extensões de arquivo ocultas).
2. Insira a unidade USB na impressora e reinicie-a.
3. Durante a inicialização, `S49extended-config` define `[remote_access]` `ssh` como `true` em
   `extended2.cfg`, exclui o arquivo de acionamento somente se a leitura de `[remote_access]` `ssh` retornar `true`, grava um registro de diagnóstico em `enable-ssh-log.txt` na unidade USB (data e hora UTC, resultado da ativação de SSH e endereços IPv4 em `eth0` e `wlan0`) e sincroniza a unidade. Se `extended2.cfg` não puder ser interpretado ou a leitura de `ssh` não retornar `true`, `enable-ssh.txt` permanece na unidade USB e `enable-ssh-log.txt` registra o erro e sugere `extended-recover.txt`.
4. A impressora aguarda em segundo plano por até 90 segundos pela resposta do Dropbear e pela atribuição de um endereço IPv4. No registro, `dropbear` indica se o serviço responde e `ssh_enable` indica se a configuração foi aplicada. Espere 2 minutos completos antes de remover a unidade USB.
5. Remova a unidade USB e verifique `enable-ssh-log.txt` se precisar confirmar
   o resultado ou descobrir o endereço IP da impressora.

`enable-ssh.txt` sempre define `ssh` como `true`. Se `ssh` era `pubkey_only`, o acionamento o substitui e o login por senha volta a funcionar até você definir `Enabled (Public key only)` novamente na interface web.

Você pode colocar `enable-ssh.txt` junto a `extended-recover.txt` na mesma unidade USB para redefinir a configuração sem perder acesso SSH. Consulte [Reativar SSH por USB](firmware_config.md#re-enabling-ssh-via-usb) para detalhes.

## Credenciais {#credentials}

- Usuário: `root` / Senha: `snapmaker`
- Usuário: `lava` / Senha: `snapmaker`

Com `Enabled (Public key only)`, essas senhas não são aceitas; entre com uma chave.

## Configurar login por chave pública {#setting-up-public-key-login}

O login por senha é necessário para enviar sua chave pública, portanto faça isso antes de mudar para `Enabled (Public key only)`:

1. Defina SSH como `Enabled` na interface web.
2. Copie sua chave pública para a impressora para cada usuário necessário, usando a senha acima:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` adiciona a chave a `~/.ssh/authorized_keys` na impressora, que é o arquivo armazenado em `/oem/printer_data/dropbear/` (consulte [Chaves autorizadas](#authorized-keys)).
3. Entre com a chave para confirmar que funciona:

   ```bash
   ssh root@<printer-ip>
   ```

4. Defina SSH como `Enabled (Public key only)` na interface web.

Se mudar para `Enabled (Public key only)` antes de enviar uma chave, você não poderá mais entrar por SSH. Use a interface web para voltar SSH a `Enabled` e envie uma chave.

## Conectar {#connecting}

```bash
ssh root@<printer-ip>
```

Substitua `<printer-ip>` pelo endereço IP da impressora.

## Chaves autorizadas {#authorized-keys}

Chaves públicas para `root` e `lava` são armazenadas em `/oem/printer_data/dropbear/`:

- `/oem/printer_data/dropbear/authorized_keys_root`
- `/oem/printer_data/dropbear/authorized_keys_lava`

Na primeira inicialização do SSH, o `~/.ssh/authorized_keys` de cada usuário é criado como link simbólico para seu arquivo acima, portanto as chaves adicionadas nele persistem entre reinicializações. Se `~/.ssh/authorized_keys` já existir como arquivo comum, ele permanece inalterado e não é movido para `/oem`.

## Chave do host {#host-key}

A chave ed25519 do host é armazenada em `/oem/printer_data/dropbear/dropbear_ed25519_host_key`. Se não existir, é gerada com `dropbearkey`. Uma chave anteriormente em `/etc/dropbear/dropbear_ed25519_host_key` é movida para lá na inicialização, portanto a impressora mantém a mesma chave de host e os clientes SSH não exibem aviso de chave alterada.

## Alterar senhas {#changing-passwords}

Para manter alterações de senha entre reinicializações, ative a persistência de dados. Consulte [Persistência de dados](data_persistence.md).

## Considerações de segurança {#security-considerations}

- SSH fornece acesso completo ao sistema da impressora
- Ative SSH somente em redes confiáveis
- Considere desativar SSH quando não estiver em uso
- Altere as credenciais padrão após o primeiro login ou use autenticação por chave pública
