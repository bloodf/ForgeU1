---
title: "Guia de instalação"
---

# Guia de instalação {#installation-guide}

Instale o ForgeU1 na Snapmaker U1 a partir de uma unidade USB.

> **Aviso**: Embora a instalação de firmware personalizado não invalide automaticamente a garantia do produto, quaisquer danos causados pela instalação ou utilização de firmware personalizado, ou a elas atribuíveis, não estão cobertos pela garantia. Utilize por sua conta e risco. Consulte os [Termos de utilização da Snapmaker](https://www.snapmaker.com/terms-of-use) para obter detalhes.
>
> O firmware personalizado destina-se a utilizadores com conhecimentos técnicos adequados. Certifique-se de que compreende as implicações antes de prosseguir.

## Pré-requisitos {#prerequisites}

- Unidade USB formatada em FAT32
- Ficheiro de firmware `.bin` transferido dos [lançamentos ForgeU1](https://github.com/bloodf/ForgeU1/releases)

## Passos de instalação {#installation-steps}

1. **Transferir firmware**
   - Obtenha o ficheiro `.bin` mais recente correspondente ao seu perfil a partir dos [lançamentos ForgeU1](https://github.com/bloodf/ForgeU1/releases):
     - `U1_extended_<version>_upgrade.bin` para instalações padrão
     - `U1_extended-afc_<version>_upgrade.bin` para hardware AFC completo por CAN (experimental)
     - `U1_extended-multiace_<version>_upgrade.bin` para Anycubic ACE através do multiACE (experimental)

2. **Preparar unidade USB**
   - Formate uma unidade USB em FAT32
   - Copie o ficheiro `.bin` transferido para a raiz da unidade USB

3. **Instalar na impressora**
   - Insira a unidade USB na impressora
   - No ecrã tátil da impressora, navegue até: `Settings` > `About` > `Firmware Version` > `Local Update`
   - Selecione o ficheiro `.bin` na unidade USB
   - Confirme a instalação
   - Aguarde que a atualização termine (a impressora será reiniciada)

## Após a instalação {#post-installation}

Após a instalação, a impressora será reiniciada automaticamente.

**Passos seguintes:**
- [Acesso SSH](ssh_access.md) - Aceda à impressora por SSH
- [Configuração do firmware](firmware_config.md) - Personalize o ForgeU1 no U1 Studio ou em `extended2.cfg`
- [Atualizações modulares divididas](modular_updates.md) - Aplique atualizações de camada mais pequenas após a instalação inicial da base `.bin`
- [Suporte de câmara](camera_support.md) - Configure a transmissão de câmara WebRTC
- [Ecrã remoto](remote_screen.md) - Ative o acesso ao ecrã remoto e o modo de apenas visualização
- [Guia de configuração de etiquetas NFC e Spoolman](nfc_spoolman_setup.md) - Etiquete as bobinas e acompanhe-as no Spoolman
- [Plugins e ferramentas complementares](plugins.md) - Configure `u1control`, `spooler` e outras ferramentas complementares

## Atualizar instalações existentes {#updating-existing-installations}

As compilações ForgeU1 incluem `https://github.com/bloodf/ForgeU1` em `/etc/FIRMWARE_SOURCE_URL` e bloqueiam as verificações OTA da Snapmaker e de `paxx12` originais. As impressoras existentes instaladas com o URL antigo `bloodf/SnapmakerU1-Extended-Firmware` também podem transferir ficheiros de lançamento `bloodf/ForgeU1`. Para atualizar a partir do Firmware Config:

1. Abra `http://<printer-ip>/firmware-config/` e aceda a **Visão geral** ou **Atualizações e cópia de segurança**.
2. Clique em **Procurar atualização modular** para atualizações de camada de ~8–15 MB no mesmo sistema operativo base, ou em **Procurar atualização de firmware** para uma imagem `.bin` completa (usa `auto` por predefinição: `stable` nas compilações de lançamento, `rolling` nas compilações contínuas).
3. Se estiver disponível uma atualização para o perfil da sua compilação, clique em **Instalar camada alargada modular** ou **Instalar atualização de firmware**. O atualizador verifica o prefixo do repositório, o tamanho do ficheiro e SHA256 antes da instalação.

A atualização local por USB continua disponível usando o ficheiro `.bin` correspondente dos [lançamentos ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Repor o firmware original {#reverting-to-stock-firmware}

Se precisar de voltar ao firmware original da Snapmaker:

1. Transfira o ficheiro `.bin` oficial da [Snapmaker U1 Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Siga os mesmos passos de instalação acima

## Recuperação por instalação direta {#flash-recovery}

Se nenhuma das opções de recuperação acima funcionar e a impressora ficar inoperacional devido a um erro (por exemplo, bloqueada no ecrã de configuração da impressora, conforme descrito em [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), pode instalar o firmware diretamente na placa principal seguindo o procedimento de [recuperação por instalação direta da U1](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery). Faça-o apenas depois de esgotar todas as outras soluções possíveis, incluindo o contacto com a equipa de apoio ao cliente da Snapmaker.

**Nota**: A recuperação por instalação direta comporta um risco maior de danificar a impressora, quer por danos físicos na placa principal quer por manuseamento incorreto durante o processo. Os utilizadores que instalem um `.bin` diretamente na placa principal atuam fora dos procedimentos e guias de resolução de problemas documentados pela Snapmaker. Utilize por sua conta e risco.

## Resolução de problemas {#troubleshooting}

- **A atualização falha**: Certifique-se de que a unidade USB está formatada em FAT32
- **Ficheiro não encontrado**: Certifique-se de que o ficheiro `.bin` está no diretório raiz da unidade USB
- **A impressora não arranca**: Tente repor o firmware original
- **O Klipper não arrancou**: Abra o Firmware Config em `http://IP/firmware-config`, aceda a **Ações** / **Recuperação** e selecione **Repor definições alargadas**. Isto repõe as definições alargadas e reinicia a impressora.
- **Sem acesso à interface Web ou bloqueado na configuração**: Coloque um ficheiro de ativação vazio numa unidade USB FAT32 e reinicie a impressora (consulte [Recuperação e reposição](firmware_config.md#recovery--reset) em [Configuração do firmware](firmware_config.md)):
  - `extended-recover.txt` — repõe a configuração alargada nos valores predefinidos
  - `full-recover.txt` — também limpa `/oem/.printer_data` e `/oem/.debug` e reinicia quando `extended-recover.txt` não é suficiente
  - `enable-ssh.txt` — volta a ativar `[remote_access]` `ssh` no arranque (pode ser combinado com `extended-recover.txt` ou `full-recover.txt`)
- **Problemas de interface Web ou de ligação Wi-Fi**: Nas definições Wi-Fi originais da impressora no ecrã tátil, ative **Enable Maximum Compatibility** e volte a ligar
- Para obter ajuda adicional, abra uma issue no [repositório GitHub do ForgeU1](https://github.com/bloodf/ForgeU1/issues)
