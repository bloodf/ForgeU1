---
title: "Zapytaj AI"
---

# Zapytaj AI {#ask-ai}

Zapytaj AI to eksperymentalny panel do rozwiązywania problemów z Snapmaker U1. Pokazuje stan drukarki w trybie tylko do odczytu i krótkie instrukcje z dokumentacji ForgeU1. Instrukcje działają bez internetu i bez modelu przeglądarki.

## Włączanie panelu {#enable-the-panel}

1. Otwórz **Konfiguracja oprogramowania układowego → Ustawienia → Integracje**.
2. Włącz **Zapytaj AI (eksperymentalne)**, gdy drukarka jest bezczynna.
3. Odśwież Fluidd, Mainsail lub Konfigurację oprogramowania układowego i otwórz **Zapytaj AI**.

Opcja jest domyślnie wyłączona. Wyłącz ją i odśwież otwarte karty drukarki, aby usunąć panel.

## Znajdź wskazówki lokalne {#find-local-guidance}

Zapytaj o wstrzymany wydruk, błąd głowicy, obraz z kamery, pierwszą warstwę lub tag RFID. Wybierz **Znajdź lokalne wskazówki**, aby sprawdzić drukarkę w bieżącej karcie. Przy pustym pytaniu panel pokazuje stan drukarki i może zaproponować instrukcję dotyczącą wstrzymanego lub nieudanego wydruku.

Panel pokazuje stan druku, aktywną głowicę oraz zmierzone i zadane temperatury grzałek. Odczyt poniżej temperatury zadanej może wynikać z normalnego nagrzewania. Porównaj go z bieżącym wykresem na pulpicie. W przypadku błędu zapisz pełny kod widoczny na ekranie drukarki.

Poradniki rozpoznają słowa kluczowe w języku panelu i po angielsku. W stanie `standby` Klipper nie zgłasza aktywnego wydruku. Kalibracja może nadal trwać.

Przy włączonym uwierzytelnianiu WWW zaloguj się przed użyciem panelu. Jeśli Moonraker lub Klipper nie może zgłosić stanu, lokalne instrukcje pozostają dostępne po wczytaniu panelu.

## Pytanie do modelu przeglądarki {#ask-the-browser-model}

**Zapytaj lokalną AI** przekazuje pytanie, stan drukarki po odfiltrowaniu danych i odpowiednią lokalną instrukcję do wbudowanego API `LanguageModel` przeglądarki. Każde kliknięcie zezwala na jedno żądanie. Przeglądarka musi udostępniać API na bezpiecznej stronie i mieć już dostępny model. Lokalnych wskazówek można używać także przez zwykły HTTP pod adresem drukarki w sieci lokalnej.

Asystent nie pobiera modelu. Jeśli przeglądarka nie ma zainstalowanego modelu, odrzuci żądanie lub przekroczy limit 20 sekund, skorzystaj z lokalnych wskazówek. Odpowiedzi modelu mogą zawierać błędy. Sprawdź je na ekranie drukarki i w podanej instrukcji ForgeU1.

## Dane i zużycie zasobów {#data-and-resource-use}

Pytania mają limit 480 znaków. Asystent wykonuje jedno stałe zapytanie o stan Moonrakera na żądanie. Odrzuca nierozpoznane pola, w tym nazwy plików, dzienniki i dowolne tekstowe komunikaty o stanie. Nie wpisuj w pytaniach haseł ani innych poufnych danych.

Drukarka udostępnia zasoby statyczne i przekazuje zapytanie o stan przez istniejący serwer internetowy. Wyszukiwanie wskazówek i odpowiedzi modelu odbywają się w przeglądarce. Asystent nie ma konta u dostawcy, klucza API ani połączenia z chmurą. Nie zapisuje historii rozmów i czyści panel przy zamknięciu. Nie może wysyłać poleceń do drukarki ani zmieniać ustawień.

Zużycie pamięci przez model zależy od urządzenia i przeglądarki. Zużycie pamięci drukarki z innymi opcjonalnymi komponentami nie zostało zmierzone.
