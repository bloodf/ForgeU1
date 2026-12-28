<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

O HTTPS está desativado por predefinição. Ative-o em **Firmware Config → Settings → Remote Access → HTTPS certificate**. O HTTPS serve o Fluidd, Mainsail, Firmware Config e os respetivos proxies nginx, incluindo câmaras, Syncthing e AI Assistant. As definições de autenticação web existentes continuam a aplicar-se.

Quando o HTTPS estiver ativo, abra a impressora na porta 443 usando `https://` e um nome abrangido pelo certificado do servidor. Pedidos externos na porta 80 são redirecionados para HTTPS, exceto pedidos de desafio ACME. Os serviços locais da impressora continuam a poder usar HTTP por loopback.

Alterar as definições HTTPS reinicia o nginx e pode fechar a página que submeteu a alteração. Abra a impressora no novo URL se a página se desligar. Use **Disabled** para regressar a HTTP e desativar a imposição de certificados de cliente. As definições e a ação de atualização do certificado são bloqueadas durante a impressão. As renovações ACME automáticas recarregam o certificado sem reiniciar o nginx.

Apenas o tráfego tratado pelo nginx recebe estas proteções. Portas de serviços diretos, como o Moonraker na porta 7125 e transmissões de câmara RTSP, mantêm os protocolos e regras de acesso existentes. Use a definição **Printer Only** do Moonraker se todos os clientes Moonraker puderem ligar-se através do nginx. Atualize os slicers e outros clientes para usar o URL HTTPS e confiar no respetivo certificado.

## Ficheiros de certificado {#certificate-files}

Use uma sessão SSH root autorizada para criar o diretório e instalar os ficheiros necessários ao modo escolhido. Mantenha os ficheiros originais de chaves e credenciais fora de armazenamento partilhado ou sincronizado.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Todos os ficheiros de entrada em `/oem/forgeu1-https` têm de ser ficheiros normais pertencentes a root com modo `0600`. Ao criar um ficheiro JSON diretamente no diretório, defina primeiro `umask 077`. O diretório também contém o certificado ativo e as chaves da conta ACME. Mantenha-o fora de armazenamento partilhado e cópias de segurança acessíveis a terceiros.

### Autoassinado {#self-signed}

Selecione **Self-signed** para criar um certificado válido durante um ano. Abrange o nome de anfitrião da impressora, o seu nome `.local` e loopback. Adicione outros nomes DNS ou endereços IP estáveis que utilize a `settings.json` antes de o ativar:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Copie o certificado público de `/oem/forgeu1-https/active/fullchain.pem` através da sua ligação SSH de confiança e importe-o para o armazenamento de confiança do navegador ou dispositivo, se suportado. Pode comparar a sua impressão digital SHA-256 com o certificado apresentado pelo navegador:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Use **Actions → Services → Update the HTTPS certificate** para o gerar novamente após adicionar um nome ou antes de expirar. Confie no novo certificado em cada cliente.

### Manual {#manual}

Instale `fullchain.pem` com o certificado final seguido dos intermédios e `key.pem` com a chave PEM não encriptada correspondente. Inclua os nomes ou endereços IP usados pelos clientes na extensão Subject Alternative Name do certificado. Liste nomes de anfitrião personalizados em `names` de `settings.json` para que o Firmware Config aceite esses anfitriões. Selecione **Manual certificate**. Após substituir os ficheiros, execute **Update the HTTPS certificate** para carregar o novo par.

### ACME {#acme}

Adicione um objeto `acme` a `settings.json` e selecione **ACME**. O diretório predefinido é Let's Encrypt. A impressora precisa de DNS funcional, relógio correto e acesso ao diretório ACME. Uma CA privada pode usar o seu próprio URL de diretório HTTPS. Para uma cadeia de confiança privada, instale o pacote CA como `/oem/forgeu1-https/acme-ca.pem` e confie na CA emissora do certificado do servidor em cada cliente.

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

O HTTP-01 exige que a CA alcance a porta 80 da impressora através de todos os endereços DNS publicados para o domínio. Use DNS-01 se o acesso HTTP não estiver disponível ou o certificado precisar de um wildcard. Para um certificado wildcard, adicione o nome exato da impressora à lista `names` de topo para que o Firmware Config aceite esse anfitrião. Para DNS-01, defina `challenge` como `dns-01` e configure um servidor DNS que aceite atualizações RFC 2136. Use uma chave TSIG autorizada apenas para os registos TXT `_acme-challenge` relevantes. A CA tem de poder consultar esses registos. Para configurar uma CA privada que exija External Account Binding (EAB), inclua ambos os campos EAB. Guarde os campos relevantes em `acme-secrets.json`:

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

A renovação é executada duas vezes por dia. Utilize **Atualizar o certificado HTTPS** para aplicar alterações ao diretório ACME, aos nomes ou ao desafio antes de a renovação automática os utilizar. A renovação lê os ficheiros de credenciais atuais. Se a emissão falhar, o certificado ativo mantém-se.

## Certificados de cliente {#client-certificates}

O mTLS acrescenta a verificação de certificados de cliente ao HTTPS do nginx. Obtenha um certificado de cliente e a respetiva chave privada de uma AC que controla. Importe-os para o navegador ou cliente, normalmente como um ficheiro PKCS#12 protegido por palavra-passe. Instale apenas o conjunto de certificados públicos da AC em que o nginx deve confiar como `/oem/forgeu1-https/client-ca.pem`.

1. Ative o HTTPS e confirme que o navegador confia no certificado do servidor.
2. Selecione **Certificados de cliente → Verificação prévia**. Abra `https://<printer-name>/https-check` no navegador que irá administrar a impressora. É redirecionado para a porta 4443, que serve apenas a verificação.
3. Selecione o certificado de cliente quando solicitado. Continue apenas se a verificação indicar `Client certificate verification: SUCCESS`. Verifique cada navegador ou cliente que precise de acesso antes de tornar o mTLS obrigatório.
4. Selecione **Obrigatório** e volte a abrir o URL HTTPS normal. A porta 4443 fecha-se. Os clientes HTTPS precisam de um certificado reconhecido pelo conjunto de certificados da AC validado na verificação prévia, além das credenciais exigidas pelas regras de autenticação Web existentes.

Para substituir a AC de cliente, certifique-se de que tem uma sessão administrativa funcional. Selecione **Desligado**, instale o conjunto de substituição e repita a verificação prévia antes de selecionar **Obrigatório**.

## Recuperação {#recovery}

Se o HTTPS ou o mTLS bloquear o acesso, coloque um ficheiro vazio chamado `https-recover.txt` na raiz de uma unidade USB e insira-a na impressora. Reinicie com a unidade inserida se o nginx estiver parado. A recuperação desativa o HTTPS e o mTLS e repõe o HTTP. A impressora remove o ficheiro de sinalização após aplicar a recuperação. Os ficheiros do certificado permanecem disponíveis para diagnóstico e reconfiguração.

Com acesso SSH como root, pode executar `/usr/local/sbin/forgeu1-https recover` para repor o HTTP sem uma unidade USB.
