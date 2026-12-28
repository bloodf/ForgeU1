<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS jest domyślnie wyłączony. Włącz go w **Konfiguracja oprogramowania układowego → Ustawienia → Zdalny dostęp → Certyfikat HTTPS**. HTTPS obsługuje Fluidd, Mainsail, panel konfiguracji i usługi przekazywane przez nginx, w tym kamery, Syncthing i asystenta AI. Obowiązują dotychczasowe ustawienia uwierzytelniania w interfejsie internetowym.

Po włączeniu HTTPS otwórz drukarkę na porcie 443, używając `https://` i nazwy objętej certyfikatem serwera. Żądania zewnętrzne na porcie 80 są przekierowywane do HTTPS, z wyjątkiem żądań weryfikacji ACME. Lokalne usługi drukarki mogą nadal używać HTTP przez interfejs pętli zwrotnej.

Zmiana ustawień HTTPS uruchamia ponownie nginx i może rozłączyć stronę wysyłającą zmianę. W takim przypadku otwórz drukarkę pod nowym adresem URL. Wybierz **Wyłączone**, aby wrócić do HTTP i przestać wymagać certyfikatów klientów. Ustawienia i aktualizacja certyfikatu są zablokowane podczas druku. Automatyczne odnowienie ACME wczytuje certyfikat bez restartu nginx.

Te zabezpieczenia dotyczą tylko ruchu obsługiwanego przez nginx. Bezpośrednie porty usług, np. Moonraker na porcie 7125 i strumienie RTSP kamer, zachowują swoje protokoły i reguły dostępu. Użyj ustawienia **Tylko drukarka** Moonrakera, jeśli wszyscy jego klienci mogą łączyć się przez nginx. Ustaw w slicerach i pozostałych klientach adres HTTPS oraz zaufanie do jego certyfikatu.

## Pliki certyfikatów {#certificate-files}

W autoryzowanej sesji SSH jako root utwórz katalog i umieść w nim pliki potrzebne w wybranym trybie. Nie przechowuj źródłowych kluczy ani danych dostępowych w udostępnionych lub synchronizowanych katalogach.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Każdy plik wejściowy w `/oem/forgeu1-https` musi być zwykłym plikiem należącym do root z uprawnieniami `0600`. Przed utworzeniem pliku JSON bezpośrednio w katalogu ustaw `umask 077`. Katalog zawiera też aktywny certyfikat i klucze konta ACME. Nie umieszczaj go w udostępnionej pamięci ani w kopiach zapasowych dostępnych dla innych osób.

### Z podpisem własnym {#self-signed}

Wybierz **Samopodpisany**, aby utworzyć certyfikat ważny przez rok. Obejmuje nazwę hosta drukarki, jej nazwę `.local` i adres pętli zwrotnej. Przed włączeniem dodaj inne używane nazwy DNS i stałe adresy IP do `settings.json`:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Skopiuj publiczny certyfikat z `/oem/forgeu1-https/active/fullchain.pem` przez zaufane połączenie SSH. Zaimportuj go do magazynu zaufanych certyfikatów przeglądarki lub urządzenia, jeśli to możliwe. Możesz porównać odcisk SHA-256 z certyfikatem wyświetlanym przez przeglądarkę:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Wybierz **Działania → Usługi → Zaktualizuj certyfikat HTTPS**, aby wygenerować go ponownie po dodaniu nazwy lub przed wygaśnięciem. Dodaj nowy certyfikat do zaufanych na każdym kliencie.

### Ręczna {#manual}

Zainstaluj `fullchain.pem` z certyfikatem serwera, po którym następują certyfikaty pośrednie, oraz `key.pem` z odpowiadającym mu nieszyfrowanym kluczem PEM. Dodaj nazwy lub adresy IP używane przez klientów do rozszerzenia Subject Alternative Name certyfikatu. Własne nazwy hostów wpisz w `names` w pliku `settings.json`, aby panel konfiguracji je akceptował. Wybierz **Certyfikat ręczny**. Po zastąpieniu plików wybierz **Zaktualizuj certyfikat HTTPS**, aby wczytać nową parę.

### ACME {#acme}

Dodaj obiekt `acme` do `settings.json`, a następnie wybierz **ACME**. Domyślny katalog należy do Let's Encrypt. Drukarka potrzebuje działającego DNS, poprawnego czasu i dostępu do katalogu ACME. Prywatny urząd certyfikacji może używać własnego adresu HTTPS katalogu. Przy prywatnym łańcuchu zaufania zainstaluj zestaw certyfikatów CA jako `/oem/forgeu1-https/acme-ca.pem` i dodaj urząd wydający certyfikat serwera do zaufanych na każdym kliencie.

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

HTTP-01 wymaga, aby urząd certyfikacji mógł połączyć się z portem 80 drukarki przez każdy adres DNS opublikowany dla domeny. Użyj DNS-01, jeśli HTTP jest niedostępny lub potrzebujesz certyfikatu wieloznacznego. Przy takim certyfikacie dodaj dokładną nazwę hosta drukarki do listy `names` na najwyższym poziomie, aby panel konfiguracji ją akceptował. Dla DNS-01 ustaw `challenge` na `dns-01` i skonfiguruj serwer DNS przyjmujący aktualizacje zgodne z RFC 2136. Użyj klucza TSIG upoważnionego tylko do właściwych rekordów TXT `_acme-challenge`. Urząd certyfikacji musi móc odpytać te rekordy. Jeśli prywatny urząd wymaga powiązania konta zewnętrznego (EAB), dodaj oba pola EAB. Zapisz odpowiednie pola w `acme-secrets.json`:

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

Odnawianie odbywa się dwa razy dziennie. Wybierz **Zaktualizuj certyfikat HTTPS**, aby zastosować zmiany katalogu ACME, nazw lub sposobu weryfikacji przed automatycznym odnowieniem. Odnawianie odczytuje bieżące pliki danych dostępowych. Nieudane wydanie pozostawia aktywny certyfikat na miejscu.

## Certyfikaty klienta {#client-certificates}

mTLS dodaje weryfikację certyfikatów klientów do HTTPS w nginx. Uzyskaj certyfikat klienta i jego klucz prywatny od urzędu certyfikacji, którym zarządzasz. Zaimportuj je do przeglądarki lub klienta, zazwyczaj jako plik PKCS#12 chroniony hasłem. Pod `/oem/forgeu1-https/client-ca.pem` zainstaluj wyłącznie publiczny zestaw certyfikatów CA, którym nginx ma ufać.

1. Włącz HTTPS i sprawdź, czy przeglądarka ufa certyfikatowi serwera.
2. Wybierz **Certyfikaty klientów → Kontrola wstępna**. Otwórz `https://<printer-name>/https-check` w przeglądarce używanej do zarządzania drukarką. Nastąpi przekierowanie na port 4443, który obsługuje tylko kontrolę certyfikatów.
3. Po wyświetleniu monitu wybierz certyfikat klienta. Kontynuuj tylko wtedy, gdy kontrola zwróci `Client certificate verification: SUCCESS`. Przed włączeniem wymogu mTLS sprawdź każdą przeglądarkę i każdego klienta, którzy potrzebują dostępu.
4. Wybierz **Wymagane** i otwórz zwykły adres HTTPS. Port 4443 zostanie zamknięty. Klienci HTTPS potrzebują certyfikatu zaufanego przez zestaw CA zweryfikowany podczas kontroli wstępnej oraz danych dostępowych wymaganych przez dotychczasowe reguły uwierzytelniania w interfejsie internetowym.

Aby zastąpić urząd certyfikacji klientów, upewnij się, że masz działającą sesję administracyjną. Wybierz **Wyłączone**, zainstaluj nowy zestaw certyfikatów i ponów kontrolę wstępną przed wybraniem **Wymagane**.

## Odzyskiwanie {#recovery}

Jeśli HTTPS lub mTLS blokuje dostęp, umieść pusty plik `https-recover.txt` w katalogu głównym nośnika USB i włóż go do drukarki. Jeśli nginx nie działa, uruchom drukarkę z włożonym nośnikiem ponownie. Odzyskiwanie wyłącza HTTPS i mTLS oraz przywraca HTTP. Drukarka usuwa plik znacznika po odzyskaniu dostępu. Pliki wejściowe certyfikatów pozostają do diagnostyki i ponownej konfiguracji.

Mając dostęp SSH jako root, możesz wykonać `/usr/local/sbin/forgeu1-https recover`, aby przywrócić HTTP bez nośnika USB.
