---
title: "Powiadomienia push"
---

# Powiadomienia push {#push-notifications}

Powiadomienia o druku, postępie, błędach i filamencie ze zdjęciami z kamery, wysyłane przez ntfy, Pushover, Gotify, Telegram, Discord, e-mail lub webhook. Możesz zmienić tekst i obraz każdego powiadomienia oraz dodawać własne.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Powiadomienie o zakończeniu druku w aplikacji ntfy ze zdjęciem zrobionym przed zaparkowaniem głowicy drukarki">

*Powiadomienie o zakończeniu druku*

[pushraker](https://github.com/noon92/pushraker) jest wbudowany w oprogramowanie, ale wysyłanie wymaga konfiguracji. Otwórz **Powiadomienia push** z listy odsyłaczy u góry [Konfiguracji oprogramowania układowego](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="Edytor powiadomienia o rozpoczęciu druku z tytułem, treścią, dostępnymi wartościami, obrazem i podglądem">

*Edytor szablonów powiadomień*

<img src="screenshots/pushraker-email.png" width="600" alt="Wiadomość e-mail o braku filamentu z listą szpul w kolejności, w jakiej użyłaby ich drukarka">

*Wiadomość e-mail o braku filamentu*

## Znane problemy {#known-issues}

1. Błąd (do wersji `pushraker` 0.4.7 włącznie): jeśli e-mail jest jedynym włączonym kanałem powiadomień, interfejs odmawia zapisania ustawień.\
   Obejście: włącz powiadomienia push w `Push`, dodaj fikcyjny serwer `ntfy`, np. `https://example.invalid`, lub kliknij `Use public server`. Następnie wyłącz powiadomienia push i zapisz ustawienia. Ntfy nie wyśle żadnego powiadomienia, co potwierdzono w logach.

## Dokumentacja pushraker {#pushraker-documentation}

- [Konfiguracja](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Wybór usługi](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Edycja powiadomień](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Własne powiadomienia](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Rozwiązywanie problemów](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Pełny przewodnik](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Pytania i pomysły zgłaszaj na [kanale pushraker](https://discord.com/channels/1086575708903571536/1561488591228510308) na Discordzie Snapmaker.
