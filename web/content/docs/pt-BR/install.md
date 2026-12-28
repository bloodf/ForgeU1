---
title: "Guia de instalação"
---

# Guia de instalação {#installation-guide}

Instale o ForgeU1 na Snapmaker U1 usando uma unidade USB.

> **Aviso**: Embora a instalação de firmware personalizado não anule automaticamente a garantia do produto, qualquer dano causado ou atribuído à instalação ou ao uso de firmware personalizado não é coberto pela garantia. Use por sua conta e risco. Consulte os [termos de uso da Snapmaker](https://www.snapmaker.com/terms-of-use) para obter detalhes.
>
> O firmware personalizado destina-se a usuários com conhecimento técnico adequado. Entenda as implicações antes de continuar.

## Pré-requisitos {#prerequisites}

- Unidade USB formatada como FAT32
- Arquivo de firmware `.bin` baixado dos [lançamentos do ForgeU1](https://github.com/bloodf/ForgeU1/releases)

## Etapas de instalação {#installation-steps}

1. **Baixar firmware**
   - Obtenha o arquivo `.bin` mais recente correspondente ao seu perfil nos [lançamentos do ForgeU1](https://github.com/bloodf/ForgeU1/releases):
     - `U1_extended_<version>_upgrade.bin` para instalações padrão
     - `U1_extended-afc_<version>_upgrade.bin` para hardware AFC completo por CAN (experimental)
     - `U1_extended-multiace_<version>_upgrade.bin` para Anycubic ACE via multiACE (experimental)

2. **Preparar unidade USB**
   - Formate uma unidade USB como FAT32
   - Copie o arquivo `.bin` baixado para a raiz da unidade USB

3. **Instalar na impressora**
   - Insira a unidade USB na impressora
   - Na tela sensível ao toque da impressora, navegue até: `Settings` > `About` > `Firmware Version` > `Local Update`
   - Selecione o arquivo `.bin` na unidade USB
   - Confirme a instalação
   - Aguarde a conclusão da atualização (a impressora será reiniciada)

## Após a instalação {#post-installation}

Após a instalação, a impressora será reiniciada automaticamente.

**Próximos passos:**
- [Acesso SSH](ssh_access.md) - Acesse a impressora por SSH
- [Configuração de firmware](firmware_config.md) - Personalize o ForgeU1 no U1 Studio ou em `extended2.cfg`
- [Atualizações modulares separadas](modular_updates.md) - Aplique atualizações menores de camada após a gravação inicial da base `.bin`
- [Suporte à câmera](camera_support.md) - Configure a transmissão de câmera WebRTC
- [Tela remota](remote_screen.md) - Ative o acesso remoto à tela e o modo somente de visualização
- [Guia de configuração de tags NFC e Spoolman](nfc_spoolman_setup.md) - Identifique seus carretéis com tags e acompanhe-os no Spoolman
- [Plugins e ferramentas complementares](plugins.md) - Configure `u1control`, `spooler` e outras ferramentas complementares

## Atualizar instalações existentes {#updating-existing-installations}

As compilações do ForgeU1 incorporam `https://github.com/bloodf/ForgeU1` em `/etc/FIRMWARE_SOURCE_URL` e bloqueiam verificações OTA da Snapmaker original e de `paxx12`. Impressoras existentes gravadas com a URL legada `bloodf/SnapmakerU1-Extended-Firmware` também podem baixar arquivos de lançamento `bloodf/ForgeU1`. Para atualizar pelo Firmware Config:

1. Abra `http://<printer-ip>/firmware-config/` e acesse **Visão geral** ou **Atualizações e backup**.
2. Clique em **Verificar atualização modular** para atualizações de camada de ~8–15 MB no mesmo sistema operacional base, ou em **Verificar atualização de firmware** para uma imagem `.bin` completa (usa `auto` por padrão: `stable` em compilações de lançamento, `rolling` em compilações contínuas).
3. Se houver uma atualização para seu perfil de compilação, clique em **Instalar camada estendida modular** ou **Instalar atualização de firmware**. O atualizador verifica o prefixo do repositório, o tamanho do arquivo e SHA256 antes de gravar.

A atualização local por USB também continua disponível usando o `.bin` correspondente dos [lançamentos do ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Voltar ao firmware original {#reverting-to-stock-firmware}

Se precisar voltar ao firmware original da Snapmaker:

1. Baixe o arquivo oficial `.bin` da [Wiki da Snapmaker U1](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Siga as mesmas etapas de instalação acima

## Recuperação da gravação {#flash-recovery}

Se nenhuma das opções de recuperação mencionadas acima funcionar e a impressora ficar inoperante devido a um erro (por exemplo, presa na tela de configuração da impressora, conforme descrito na [issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), você pode gravar o firmware diretamente na placa principal da impressora seguindo o procedimento de [recuperação de gravação da U1](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery). Isso só deve ser feito após esgotar todas as outras soluções possíveis, incluindo a colaboração com o suporte ao cliente da Snapmaker.

**Observação**: A recuperação da gravação apresenta maior risco de danificar a impressora, seja por dano físico à placa principal ou por manuseio incorreto durante o processo. Usuários que gravam um `.bin` diretamente na placa principal agem fora dos procedimentos e guias de diagnóstico documentados pela Snapmaker. Use por sua conta e risco.

## Diagnóstico {#troubleshooting}

- **Falha na atualização**: Verifique se a unidade USB está formatada como FAT32
- **Arquivo não encontrado**: Verifique se o arquivo `.bin` está no diretório raiz da unidade USB
- **A impressora não inicializa**: Tente voltar ao firmware original
- **Falha ao iniciar o Klipper**: Abra o Firmware Config em `http://IP/firmware-config`, acesse **Ações** / **Recuperação** e selecione **Redefinir configurações estendidas**. Isso redefine as configurações estendidas e reinicia a impressora.
- **Sem acesso à interface web ou preso na configuração**: Coloque um arquivo de acionamento vazio em uma unidade USB FAT32 e reinicie a impressora (consulte [Recuperação e redefinição](firmware_config.md#recovery--reset) em [Configuração de firmware](firmware_config.md)):
  - `extended-recover.txt` — redefine a configuração estendida para os padrões
  - `full-recover.txt` — também limpa `/oem/.printer_data` e `/oem/.debug` e reinicia quando `extended-recover.txt` não é suficiente
  - `enable-ssh.txt` — reativa `[remote_access]` `ssh` na inicialização (pode ser combinado com `extended-recover.txt` ou `full-recover.txt`)
- **Problemas na interface web ou conexão Wi-Fi**: Nas configurações originais de Wi-Fi da impressora na tela sensível ao toque, ative **Enable Maximum Compatibility** e reconecte
- Para obter mais ajuda, abra uma issue no [repositório do ForgeU1 no GitHub](https://github.com/bloodf/ForgeU1/issues)
