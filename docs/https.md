<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS

HTTPS is off by default. Enable it in **Firmware Config → Settings → Remote Access → HTTPS certificate**. HTTPS serves Fluidd, Mainsail, Firmware Config and their nginx proxies, including cameras, Syncthing and AI Assistant. Existing web authentication settings still apply.

When HTTPS is enabled, open the printer on port 443 using `https://` and a name covered by the server certificate. External requests on port 80 redirect to HTTPS, except ACME challenge requests. Local printer services can still use HTTP over loopback.

Changing HTTPS settings restarts nginx and can close the page that submitted the change. Open the printer at its new URL if the page disconnects. Use **Disabled** to return to HTTP and turn off client certificate enforcement. The settings and certificate update action are blocked during printing. Automatic ACME renewals reload the certificate without restarting nginx.

Only traffic handled by nginx receives these protections. Direct service ports, such as Moonraker on port 7125 and RTSP camera streams, keep their existing protocols and access rules. Use the Moonraker **Printer Only** setting if all Moonraker clients can connect through nginx. Update slicers and other clients to use the HTTPS URL and trust its certificate.

## Certificate files

Use an authorized root SSH session to create the directory and install any files your mode needs. Keep source key and credential files off shared or synced storage.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

All input files under `/oem/forgeu1-https` must be regular files owned by root with mode `0600`. When creating a JSON file directly in the directory, set `umask 077` first. The directory also holds the active certificate and ACME account keys. Keep it out of shared storage and backups that other people can read.

### Self-signed

Select **Self-signed** to create a certificate valid for one year. It covers the printer hostname, its `.local` name, and loopback. Add any other DNS names or stable IP addresses you use to `settings.json` before enabling it:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Copy the public certificate from `/oem/forgeu1-https/active/fullchain.pem` over your trusted SSH connection and import it into your browser or device trust store if supported. You can compare its SHA-256 fingerprint with the certificate presented by the browser:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Use **Actions → Services → Update the HTTPS certificate** to regenerate it after adding a name or before expiry. Trust the new certificate on each client.

### Manual

Install `fullchain.pem` with the leaf certificate followed by its intermediates and `key.pem` with the matching unencrypted PEM key. Include the names or IP addresses clients use in the certificate's Subject Alternative Name extension. List custom hostnames under `names` in `settings.json` so Firmware Config can accept those hosts. Select **Manual certificate**. After replacing the files, run **Update the HTTPS certificate** to load the new pair.

### ACME

Add an `acme` object to `settings.json`, then select **ACME**. The default directory is Let's Encrypt. The printer needs working DNS, a correct clock and access to the ACME directory. A private CA can use its own HTTPS directory URL. For a private trust chain, install the CA bundle as `/oem/forgeu1-https/acme-ca.pem` and trust the server certificate's issuing CA on each client.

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

HTTP-01 requires the CA to reach the printer's port 80 through every DNS address published for the domain. Use DNS-01 if HTTP reachability is unavailable or the certificate needs a wildcard. For a wildcard certificate, add the printer's exact hostname to the top-level `names` list so Firmware Config accepts that host. For DNS-01, set `challenge` to `dns-01` and configure a DNS server that accepts RFC 2136 updates. Use a TSIG key authorized only for the relevant `_acme-challenge` TXT records. The CA must be able to query those records. To configure a private CA that requires External Account Binding (EAB), include both EAB fields. Save the relevant fields in `acme-secrets.json`:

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

Renewal runs twice daily. Use **Update the HTTPS certificate** to apply edits to the ACME directory, names or challenge before automatic renewal uses them. Renewal reads the current credential files. Failed issuance leaves the active certificate in place.

## Client certificates

mTLS adds client certificate verification to nginx HTTPS. Obtain a client certificate and its private key from a CA you control. Import them into the browser or client, usually as a password-protected PKCS#12 file. Install only the public CA bundle that nginx should trust as `/oem/forgeu1-https/client-ca.pem`.

1. Enable HTTPS and confirm the browser trusts the server certificate.
2. Choose **Client certificates → Preflight**. Open `https://<printer-name>/https-check` from the browser that will administer the printer. It redirects to port 4443, which serves only the verification check.
3. Select your client certificate when prompted. Continue only if the check reports `Client certificate verification: SUCCESS`. Verify each browser or client that needs access before enforcing mTLS.
4. Choose **Required**, then reopen the regular HTTPS URL. Port 4443 closes. HTTPS clients need a certificate trusted by the CA bundle validated during preflight, plus any credentials the existing web authentication rules require.

To replace the client CA, make sure you have a working administrative session. Select **Off**, install the replacement bundle, and repeat preflight before choosing **Required**.

## Recovery

If HTTPS or mTLS blocks access, put an empty file named `https-recover.txt` in the root of a USB drive and insert it into the printer. Reboot with the drive inserted if nginx is down. Recovery disables HTTPS and mTLS and restores HTTP. The printer removes the marker after applying recovery. The certificate inputs remain available for troubleshooting and reconfiguration.

With root SSH access you can run `/usr/local/sbin/forgeu1-https recover` to restore HTTP without a USB drive.
