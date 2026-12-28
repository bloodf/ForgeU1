<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS 預設關閉。請在 **Firmware Config → Settings → Remote Access → HTTPS certificate** 啟用。HTTPS 服務涵蓋 Fluidd、Mainsail、Firmware Config 及其 nginx 代理，包括相機、Syncthing 和 AI Assistant。現有網頁驗證設定仍然適用。

啟用 HTTPS 後，使用 `https://` 與伺服器憑證涵蓋的名稱，透過連接埠 443 開啟印表機。連接埠 80 的外部請求會重新導向至 HTTPS，ACME 驗證請求除外。印表機本機服務仍可透過 loopback 使用 HTTP。

變更 HTTPS 設定會重新啟動 nginx，並可能關閉提交變更的頁面。若頁面中斷連線，請使用新網址開啟印表機。選擇 **Disabled** 可恢復 HTTP 並關閉用戶端憑證強制驗證。列印期間無法變更設定或執行憑證更新動作。ACME 自動續期會重新載入憑證，不會重新啟動 nginx。

只有 nginx 處理的流量受到這些保護。直接服務連接埠，例如連接埠 7125 上的 Moonraker 和 RTSP 相機串流，仍使用現有通訊協定及存取規則。如果所有 Moonraker 用戶端都能透過 nginx 連線，請使用 Moonraker 的 **Printer Only** 設定。請更新切片軟體及其他用戶端，使用 HTTPS 網址並信任其憑證。

## 憑證檔案 {#certificate-files}

使用經授權的 root SSH 工作階段建立目錄，並安裝所選模式需要的檔案。不要將來源私鑰與憑證資料檔案放在共用或同步的儲存空間。

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

`/oem/forgeu1-https` 下的所有輸入檔案都必須是 root 擁有、權限為 `0600` 的一般檔案。直接在目錄中建立 JSON 檔案時，請先設定 `umask 077`。此目錄也存放作用中的憑證與 ACME 帳號金鑰。請勿將它放在其他人可讀取的共用儲存空間或備份中。

### 自簽憑證 {#self-signed}

選擇 **Self-signed** 可建立有效期一年的憑證，涵蓋印表機主機名稱、其 `.local` 名稱與 loopback。啟用前，請將使用的其他 DNS 名稱或固定 IP 位址加入 `settings.json`：

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

透過可信任的 SSH 連線從 `/oem/forgeu1-https/active/fullchain.pem` 複製公開憑證，並在支援時匯入瀏覽器或裝置的信任存放區。您可以將其 SHA-256 指紋與瀏覽器顯示的憑證比較：

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

新增名稱後或到期前，使用 **Actions → Services → Update the HTTPS certificate** 重新產生憑證。請在每個用戶端信任新憑證。

### 手動 {#manual}

安裝 `fullchain.pem`，依序放入終端憑證及其中繼憑證，並將相符的未加密 PEM 私鑰安裝為 `key.pem`。在憑證的 Subject Alternative Name 擴充欄位中加入用戶端使用的名稱或 IP 位址。將自訂主機名稱列於 `settings.json` 中的 `names`，讓 Firmware Config 接受這些主機。選擇 **Manual certificate**。取代檔案後，執行 **Update the HTTPS certificate** 載入新的一組憑證與私鑰。

### ACME {#acme}

在 `settings.json` 加入 `acme` 物件，然後選擇 **ACME**。預設目錄為 Let's Encrypt。印表機需要正常運作的 DNS、正確的時鐘，以及 ACME 目錄存取權。私有 CA 可使用自己的 HTTPS 目錄網址。若使用私有信任鏈，請將 CA 憑證組安裝為 `/oem/forgeu1-https/acme-ca.pem`，並在每個用戶端信任伺服器憑證的簽發 CA。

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

HTTP-01 要求 CA 能透過網域公布的每個 DNS 位址連到印表機的連接埠 80。若無法透過 HTTP 連線或憑證需要萬用字元，請使用 DNS-01。若使用萬用字元憑證，請將印表機的完整主機名稱加入最上層的 `names` 清單，讓 Firmware Config 接受該主機。使用 DNS-01 時，將 `challenge` 設為 `dns-01`，並設定接受 RFC 2136 更新的 DNS 伺服器。使用只獲授權更新相關 `_acme-challenge` TXT 紀錄的 TSIG 金鑰。CA 必須能查詢這些紀錄。若要設定需要 External Account Binding（EAB）的私有 CA，請包含兩個 EAB 欄位。將相關欄位儲存於 `acme-secrets.json`：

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

續期每天執行兩次。在自動續期使用變更前，請使用 **Update the HTTPS certificate** 套用對 ACME 目錄、名稱或驗證方式的修改。續期會讀取目前的憑證資料檔案。簽發失敗時，作用中的憑證會保留。

## 用戶端憑證 {#client-certificates}

mTLS 為 nginx HTTPS 加入用戶端憑證驗證。請向您控制的 CA 取得用戶端憑證及其私鑰。將它們匯入瀏覽器或用戶端，通常使用受密碼保護的 PKCS#12 檔案。只將 nginx 應信任的公開 CA 憑證組安裝為 `/oem/forgeu1-https/client-ca.pem`。

1. 啟用 HTTPS 並確認瀏覽器信任伺服器憑證。
2. 選擇 **Client certificates → Preflight**。在用來管理印表機的瀏覽器中開啟 `https://<printer-name>/https-check`。它會重新導向至只提供驗證檢查的連接埠 4443。
3. 出現提示時選擇用戶端憑證。只有檢查結果顯示 `Client certificate verification: SUCCESS` 才可繼續。強制啟用 mTLS 前，請驗證每個需要存取的瀏覽器或用戶端。
4. 選擇 **Required**，然後重新開啟一般 HTTPS 網址。連接埠 4443 會關閉。HTTPS 用戶端需要預檢期間驗證之 CA 憑證組所信任的憑證，以及現有網頁驗證規則要求的任何登入資料。

若要取代用戶端 CA，請先確保有可用的管理工作階段。選擇 **Off**，安裝替代憑證組，再次執行預檢後才選擇 **Required**。

## 復原 {#recovery}

如果 HTTPS 或 mTLS 阻止存取，請在 USB 隨身碟根目錄放置名為 `https-recover.txt` 的空檔案，並將隨身碟插入印表機。若 nginx 已停止，請保持隨身碟插入並重新啟動。復原程序會停用 HTTPS 和 mTLS，並恢復 HTTP。套用復原後，印表機會移除標記檔。憑證輸入檔案仍會保留，供疑難排解與重新設定使用。

若有 root SSH 存取權，可以執行 `/usr/local/sbin/forgeu1-https recover` 恢復 HTTP，無須使用 USB 隨身碟。
