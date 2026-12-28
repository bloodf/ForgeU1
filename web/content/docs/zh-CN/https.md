<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS 默认关闭。在 **Firmware Config → 设置 → 远程访问 → HTTPS 证书**中启用。HTTPS 为 Fluidd、Mainsail、Firmware Config 及其 nginx 代理提供服务，包括摄像头、Syncthing 和 AI Assistant。现有网页身份验证设置仍然适用。

启用 HTTPS 后，使用 `https://` 和服务器证书涵盖的名称，通过端口 443 打开打印机。端口 80 上的外部请求会重定向到 HTTPS，ACME 质询请求除外。本地打印机服务仍可通过回环接口使用 HTTP。

更改 HTTPS 设置会重启 nginx，可能关闭提交更改的页面。如果页面断开，请通过新 URL 打开打印机。使用**禁用**可返回 HTTP 并关闭客户端证书强制验证。打印期间禁止更改设置和执行证书更新操作。ACME 自动续期会重新加载证书，无需重启 nginx。

只有 nginx 处理的流量受到这些保护。直接服务端口，例如端口 7125 上的 Moonraker 和 RTSP 摄像头流，保留原有协议和访问规则。如果所有 Moonraker 客户端均可通过 nginx 连接，请使用 Moonraker 的**仅打印机**设置。将切片软件和其他客户端更新为使用 HTTPS URL 并信任其证书。

## 证书文件 {#certificate-files}

使用经授权的 root SSH 会话创建目录并安装所选模式需要的文件。不要将源密钥和凭据文件存放在共享或同步存储中。

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

`/oem/forgeu1-https` 下的所有输入文件必须是 root 所有、权限为 `0600` 的普通文件。直接在该目录中创建 JSON 文件时，请先设置 `umask 077`。该目录还包含活动证书和 ACME 账户密钥。请勿将其放入共享存储或其他人可读取的备份中。

### 自签名 {#self-signed}

选择**自签名**可创建有效期一年的证书。它涵盖打印机主机名、其 `.local` 名称和回环地址。启用前，请将使用的其他 DNS 名称或稳定 IP 地址添加到 `settings.json`：

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

通过可信 SSH 连接从 `/oem/forgeu1-https/active/fullchain.pem` 复制公开证书，并在受支持时将其导入浏览器或设备的信任存储。可以将其 SHA-256 指纹与浏览器提供的证书进行比较：

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

添加名称后或证书到期前，使用**操作 → 服务 → 更新 HTTPS 证书**重新生成证书。在每个客户端上信任新证书。

### 手动 {#manual}

安装 `fullchain.pem`，其中依次包含终端实体证书及中间证书；安装 `key.pem`，其中包含匹配的未加密 PEM 密钥。在证书的主题备用名称扩展中包含客户端使用的名称或 IP 地址。在 `settings.json` 的 `names` 下列出自定义主机名，使 Firmware Config 接受这些主机。选择**手动证书**。替换文件后，运行**更新 HTTPS 证书**以加载新证书和密钥。

### ACME {#acme}

在 `settings.json` 中添加 `acme` 对象，然后选择 **ACME**。默认证书目录为 Let's Encrypt。打印机需要可用的 DNS、正确的时钟以及访问 ACME 目录的能力。私有 CA 可使用自己的 HTTPS 目录 URL。对于私有信任链，请将 CA 证书包安装为 `/oem/forgeu1-https/acme-ca.pem`，并在每个客户端上信任服务器证书的颁发 CA。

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

HTTP-01 要求 CA 能通过为域名发布的每个 DNS 地址访问打印机端口 80。如果无法通过 HTTP 访问，或证书需要通配符，请使用 DNS-01。对于通配符证书，请将打印机的确切主机名添加到顶层 `names` 列表，使 Firmware Config 接受该主机。对于 DNS-01，将 `challenge` 设为 `dns-01`，并配置接受 RFC 2136 更新的 DNS 服务器。使用仅获准修改相关 `_acme-challenge` TXT 记录的 TSIG 密钥。CA 必须能够查询这些记录。要配置需要外部账户绑定（EAB）的私有 CA，请同时包含两个 EAB 字段。将相关字段保存到 `acme-secrets.json`：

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

续期每天运行两次。修改 ACME 目录、名称或质询后，请使用**更新 HTTPS 证书**应用更改，然后自动续期才会使用这些更改。续期读取当前凭据文件。签发失败时活动证书保持不变。

## 客户端证书 {#client-certificates}

mTLS 为 nginx HTTPS 添加客户端证书验证。从您控制的 CA 获取客户端证书及其私钥。将其导入浏览器或客户端，通常使用受密码保护的 PKCS#12 文件。仅将 nginx 应信任的公开 CA 证书包安装为 `/oem/forgeu1-https/client-ca.pem`。

1. 启用 HTTPS 并确认浏览器信任服务器证书。
2. 选择**客户端证书 → 预检**。在用于管理打印机的浏览器中打开 `https://<printer-name>/https-check`。它会重定向到端口 4443，该端口仅提供验证检查。
3. 提示时选择客户端证书。仅当检查报告 `Client certificate verification: SUCCESS` 时继续。强制启用 mTLS 前，请验证每个需要访问的浏览器或客户端。
4. 选择**必需**，然后重新打开常规 HTTPS URL。端口 4443 会关闭。HTTPS 客户端需要受预检期间验证的 CA 证书包信任的证书，以及现有网页身份验证规则要求的任何凭据。

要替换客户端 CA，请确保已有可用的管理会话。选择**关闭**，安装替换证书包，然后在选择**必需**前再次执行预检。

## 恢复 {#recovery}

如果 HTTPS 或 mTLS 阻止访问，请在 USB 驱动器根目录中放置名为 `https-recover.txt` 的空文件，并将其插入打印机。如果 nginx 已停止，请在插入驱动器的情况下重启。恢复操作会禁用 HTTPS 和 mTLS 并恢复 HTTP。应用恢复后打印机会删除该标记。证书输入文件仍可用于故障排除和重新配置。

如果具有 root SSH 访问权限，可以运行 `/usr/local/sbin/forgeu1-https recover`，无需 USB 驱动器即可恢复 HTTP。
