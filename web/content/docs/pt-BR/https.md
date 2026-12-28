<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

O HTTPS está desativado por padrão. Ative-o em **Firmware Config → Configurações → Acesso remoto → Certificado HTTPS**. O HTTPS serve Fluidd, Mainsail, Firmware Config e seus proxies nginx, incluindo câmeras, Syncthing e AI Assistant. As configurações existentes de autenticação web continuam válidas.

Quando HTTPS estiver ativado, abra a impressora na porta 443 usando `https://` e um nome coberto pelo certificado do servidor. Solicitações externas na porta 80 são redirecionadas para HTTPS, exceto solicitações de desafio ACME. Serviços locais da impressora ainda podem usar HTTP por loopback.

Alterar configurações HTTPS reinicia o nginx e pode fechar a página que enviou a alteração. Abra a impressora na nova URL se a página desconectar. Use **Desativado** para voltar ao HTTP e desativar a exigência de certificado de cliente. As configurações e a ação de atualização do certificado ficam bloqueadas durante a impressão. Renovações ACME automáticas recarregam o certificado sem reiniciar o nginx.

Somente o tráfego tratado pelo nginx recebe essas proteções. Portas diretas de serviços, como Moonraker na porta 7125 e transmissões RTSP de câmera, mantêm seus protocolos e regras de acesso existentes. Use a configuração **Somente impressora** do Moonraker se todos os clientes Moonraker puderem conectar pelo nginx. Atualize fatiadores e outros clientes para usar a URL HTTPS e confiar em seu certificado.

## Arquivos de certificado {#certificate-files}

Use uma sessão SSH root autorizada para criar o diretório e instalar os arquivos necessários ao seu modo. Mantenha arquivos de chaves e credenciais de origem fora de armazenamento compartilhado ou sincronizado.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Todos os arquivos de entrada em `/oem/forgeu1-https` devem ser arquivos regulares pertencentes ao root com modo `0600`. Ao criar um arquivo JSON diretamente no diretório, defina `umask 077` primeiro. O diretório também contém o certificado ativo e as chaves da conta ACME. Mantenha-o fora de armazenamento compartilhado e backups legíveis por outras pessoas.

### Autoassinado {#self-signed}

Selecione **Autoassinado** para criar um certificado válido por um ano. Ele cobre o nome de host da impressora, seu nome `.local` e loopback. Adicione quaisquer outros nomes DNS ou endereços IP estáveis usados em `settings.json` antes de ativá-lo:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Copie o certificado público de `/oem/forgeu1-https/active/fullchain.pem` pela conexão SSH confiável e importe-o para o repositório de confiança do navegador ou dispositivo, se suportado. Você pode comparar sua impressão digital SHA-256 com a do certificado apresentado pelo navegador:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Use **Ações → Serviços → Atualizar o certificado HTTPS** para gerá-lo novamente após adicionar um nome ou antes do vencimento. Confie no novo certificado em cada cliente.

### Manual {#manual}

Instale `fullchain.pem` com o certificado final seguido dos intermediários e `key.pem` com a chave PEM correspondente sem criptografia. Inclua os nomes ou endereços IP usados pelos clientes na extensão Subject Alternative Name do certificado. Liste nomes de host personalizados em `names` de `settings.json` para que o Firmware Config aceite esses hosts. Selecione **Certificado manual**. Após substituir os arquivos, execute **Atualizar o certificado HTTPS** para carregar o novo par.

### ACME {#acme}

Adicione um objeto `acme` a `settings.json` e selecione **ACME**. O diretório padrão é o Let's Encrypt. A impressora precisa de DNS funcional, relógio correto e acesso ao diretório ACME. Uma CA privada pode usar sua própria URL HTTPS de diretório. Para uma cadeia de confiança privada, instale o pacote da CA como `/oem/forgeu1-https/acme-ca.pem` e confie na CA emissora do certificado do servidor em cada cliente.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

HTTP-01 exige que a CA alcance a porta 80 da impressora por todos os endereços DNS publicados para o domínio. Use DNS-01 se o acesso HTTP não estiver disponível ou se o certificado precisar de um curinga. Para um certificado curinga, adicione o nome de host exato da impressora à lista `names` de nível superior para que o Firmware Config aceite esse host. Para DNS-01, defina `challenge` como `dns-01` e configure um servidor DNS que aceite atualizações RFC 2136. Use uma chave TSIG autorizada somente para os registros TXT `_acme-challenge` relevantes. A CA deve conseguir consultar esses registros. Para configurar uma CA privada que exija External Account Binding (EAB), inclua ambos os campos EAB. Salve os campos relevantes em `acme-secrets.json`:

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

A renovação ocorre duas vezes ao dia. Use **Atualizar o certificado HTTPS** para aplicar alterações ao diretório ACME, nomes ou desafio antes que a renovação automática os utilize. A renovação lê os arquivos de credenciais atuais. Uma emissão malsucedida mantém o certificado ativo.

## Certificados de cliente {#client-certificates}

O mTLS adiciona verificação de certificado de cliente ao HTTPS do nginx. Obtenha um certificado de cliente e sua chave privada de uma CA sob seu controle. Importe-os no navegador ou cliente, normalmente como arquivo PKCS#12 protegido por senha. Instale somente o pacote público da CA em que o nginx deve confiar como `/oem/forgeu1-https/client-ca.pem`.

1. Ative HTTPS e confirme que o navegador confia no certificado do servidor.
2. Escolha **Certificados de cliente → Pré-verificação**. Abra `https://<printer-name>/https-check` no navegador que administrará a impressora. Ele redireciona para a porta 4443, que oferece apenas a verificação.
3. Selecione seu certificado de cliente quando solicitado. Continue somente se a verificação informar `Client certificate verification: SUCCESS`. Verifique cada navegador ou cliente que precisa de acesso antes de exigir mTLS.
4. Escolha **Obrigatório** e reabra a URL HTTPS normal. A porta 4443 é fechada. Clientes HTTPS precisam de um certificado confiável para o pacote da CA validado na pré-verificação, além das credenciais exigidas pelas regras existentes de autenticação web.

Para substituir a CA de cliente, confirme que você tem uma sessão administrativa funcional. Selecione **Desligado**, instale o pacote substituto e repita a pré-verificação antes de escolher **Obrigatório**.

## Recuperação {#recovery}

Se HTTPS ou mTLS bloquear o acesso, coloque um arquivo vazio chamado `https-recover.txt` na raiz de uma unidade USB e insira-a na impressora. Reinicie com a unidade inserida se o nginx estiver parado. A recuperação desativa HTTPS e mTLS e restaura HTTP. A impressora remove o marcador após aplicar a recuperação. Os arquivos de entrada dos certificados permanecem disponíveis para diagnóstico e reconfiguração.

Com acesso SSH root, você pode executar `/usr/local/sbin/forgeu1-https recover` para restaurar HTTP sem uma unidade USB.
