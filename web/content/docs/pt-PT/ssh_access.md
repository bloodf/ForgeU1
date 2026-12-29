---
title: "Acesso SSH"
---

# Acesso SSH {#ssh-access}

A partir de v1.2.0, o acesso SSH é suportado nativamente através da interface gráfica da impressora.

Navegue até `Settings` > `Maintenance` > `Root Access` > Agree (desloque para baixo para aceitar) > `Open`.

Ative ou desative SSH na interface Web da impressora:

1. Abra `http://<printer-ip>/firmware-config/` num navegador.
2. Desloque até à secção de acesso SSH e escolha uma das opções:
   - `Enabled` - início de sessão por palavra-passe e chave pública
   - `Enabled (Public key only)` - início de sessão apenas por chave pública, palavra-passe desativada
   - `Disabled`

## Ativar SSH por USB {#enabling-ssh-via-usb}

Se a configuração inicial não puder terminar ou não conseguir aceder ao ecrã tátil ou à interface Web — por exemplo, após usar `extended-recover.txt` ou `full-recover.txt`, que repõem ambos `[remote_access]` `ssh` para `false` — pode ativar SSH no arranque com uma unidade USB FAT32:

1. Crie um ficheiro vazio chamado `enable-ssh.txt` numa unidade USB FAT32
   (`enable-ssh.txt.txt` também é reconhecido no Windows com extensões de ficheiro ocultas).
2. Insira a unidade USB na impressora e reinicie-a.
3. Durante o arranque, `S49extended-config` define `[remote_access]` `ssh` como `true` em
   `extended2.cfg`, elimina o ficheiro de ativação apenas se `[remote_access]` `ssh` for lido de volta como `true`, escreve um registo de diagnóstico em `enable-ssh-log.txt` na unidade USB (data e hora UTC, resultado da ativação SSH e endereços IPv4 em `eth0` e `wlan0`) e sincroniza a unidade. Se `extended2.cfg` não puder ser interpretado ou `ssh` não for lido de volta como `true`, `enable-ssh.txt` permanece na unidade USB e `enable-ssh-log.txt` regista o erro e sugere `extended-recover.txt`.
4. A impressora aguarda em segundo plano até 90 segundos pela resposta do Dropbear e pela atribuição de um endereço IPv4. No registo, `dropbear` indica se o serviço responde e `ssh_enable` indica se a definição foi aplicada. Aguarde 2 minutos completos antes de retirar a unidade USB.
5. Retire a unidade USB e verifique `enable-ssh-log.txt` se precisar de confirmar
   o resultado ou consultar o endereço IP da impressora.

`enable-ssh.txt` define sempre `ssh` como `true`. Se `ssh` fosse `pubkey_only`, o ficheiro de ativação substitui-o e o início de sessão por palavra-passe volta a funcionar até definir novamente `Enabled (Public key only)` na interface Web.

Pode colocar `enable-ssh.txt` juntamente com `extended-recover.txt` na mesma unidade USB para repor a configuração sem perder acesso SSH. Consulte [Voltar a ativar SSH por USB](firmware_config.md#re-enabling-ssh-via-usb) para obter detalhes.

## Credenciais {#credentials}

- Utilizador: `root` / Palavra-passe: `snapmaker`
- Utilizador: `lava` / Palavra-passe: `snapmaker`

Com `Enabled (Public key only)`, estas palavras-passe não são aceites; inicie sessão com uma chave.

## Configurar início de sessão por chave pública {#setting-up-public-key-login}

É necessário iniciar sessão por palavra-passe para carregar a chave pública, pelo que deve fazê-lo antes de mudar para `Enabled (Public key only)`:

1. Defina SSH como `Enabled` na interface Web.
2. Copie a chave pública para a impressora para cada utilizador necessário, usando a palavra-passe acima:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` acrescenta a chave a `~/.ssh/authorized_keys` na impressora, que é uma ligação para um ficheiro no armazenamento persistente (consulte [Chaves autorizadas](#authorized-keys)).
3. Inicie sessão com a chave para confirmar que funciona:

   ```bash
   ssh root@<printer-ip>
   ```

4. Defina SSH como `Enabled (Public key only)` na interface Web.

Se mudar para `Enabled (Public key only)` antes de carregar uma chave, deixa de poder iniciar sessão por SSH. Use a interface Web para voltar a definir SSH como `Enabled` e carregar uma chave.

## Ligar {#connecting}

```bash
ssh root@<printer-ip>
```

Substitua `<printer-ip>` pelo endereço IP da impressora.

## Chaves autorizadas {#authorized-keys}

As chaves públicas são guardadas num diretório separado para cada utilizador:

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

Só o `root` pode abrir `/oem/dropbear/`. O firmware de origem atribui ao `lava` tudo o que está em `/oem/printer_data/` em cada arranque, pelo que as chaves do `root` são mantidas fora dele.

Na primeira vez que o SSH arranca, o `~/.ssh/authorized_keys` de cada utilizador é criado como ligação simbólica para o ficheiro acima, pelo que as chaves aí adicionadas persistem após reinícios. Se `~/.ssh/authorized_keys` já existir como ficheiro normal, mantém-se inalterado e não é movido para `/oem`.

As versões anteriores guardavam as chaves do `root` em `authorized_keys_root`, em `/oem/printer_data/dropbear/`. No primeiro arranque do SSH após a atualização, esse ficheiro é movido para `/oem/dropbear/`, e uma ligação simbólica `/root/.ssh/authorized_keys` para o caminho antigo é substituída por uma para o novo. A mudança acontece uma única vez. O `lava` podia escrever no ficheiro antigo, por isso confirme que `/oem/dropbear/authorized_keys_root` lista apenas chaves que reconhece.

A configuração do SSH ignora ficheiros ou diretórios de chaves que sejam ligações simbólicas e regista o caminho.

## Chave do anfitrião {#host-key}

A chave de anfitrião ed25519 é guardada em `/oem/dropbear/dropbear_ed25519_host_key`, que só o `root` pode ler. Se não existir, é gerada com `dropbearkey`. Uma chave `dropbear_ed25519_host_key` anteriormente em `/oem/printer_data/dropbear/` é movida para esse local uma única vez, no primeiro arranque do SSH após a atualização. Se não houver nenhuma, é movida em vez disso a chave em `/etc/dropbear/dropbear_ed25519_host_key`. Em ambos os casos, a impressora mantém a mesma chave de anfitrião e os clientes SSH não apresentam um aviso de alteração de chave.

Em atualizações a partir de versões anteriores, a chave de anfitrião migrada estava guardada em `/oem/printer_data/dropbear/`, onde o `lava` a podia ler. Para gerar uma chave nova, elimine `/oem/dropbear/dropbear_ed25519_host_key`, e `/etc/dropbear/dropbear_ed25519_host_key` se existir, e reinicie o SSH. Os clientes SSH passam então a apresentar um aviso de alteração de chave.

## Alterar palavras-passe {#changing-passwords}

Para conservar alterações de palavras-passe após reinícios, ative a persistência de dados. Consulte [Persistência de dados](data_persistence.md).

## Considerações de segurança {#security-considerations}

- O SSH fornece acesso completo ao sistema da impressora
- Ative SSH apenas em redes fidedignas
- Considere desativar SSH quando não for necessário
- Altere as credenciais predefinidas após o primeiro início de sessão ou use autenticação por chave pública
