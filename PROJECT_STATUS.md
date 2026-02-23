# Status Projektu: Theatre Prompter

Ten plik służy do śledzenia celów, postępów i kolejnych kroków. Należy go aktualizować po każdej większej zmianie.

## 🎯 Główny Cel
Stworzyć aplikację Python, która słucha dialogów ze sceny i wysyła komendy OSC do GrandMA3 w odpowiednich momentach skryptu.

## 🛠️ Stack Technologiczny
- **Język:** Python 3
- **GUI:** CustomTkinter (Dark mode)
- **STT:** Vosk (Offline)
- **Komunikacja:** python-osc (OSC Client)
- **Logika tekstu:** TheFuzz (Fuzzy matching)

## 📅 Dziennik Postępów
- **[2026-02-21]**: Inicjalizacja projektu. Utworzono strukturę katalogów, git repo i pliki konfiguracyjne. Ustalono format pliku tekstowego.
- **[2026-02-23]**: Naprawiono błędy składniowe w parserze i kliencie OSC. Zoptymalizowano wyświetlanie skryptu w GUI (płynne przewijanie, tagowanie). Aplikacja uruchamia się poprawnie.

## 📋 Lista Zadań (To-Do)

### Faza 1: Fundamenty
- [x] Utworzenie struktury projektu i Git.
- [x] Zdefiniowanie formatu pliku skryptu (`.txt`).
- [x] Napisanie parsera skryptu (wczytywanie tekstu i triggerów do pamięci).

### Faza 2: Silnik Audio (STT)
- [x] Integracja biblioteki Vosk.
- [x] Pobranie i testowanie modelu polskiego.
- [x] Implementacja wątku nasłuchującego audio.

### Faza 3: Logika Dopasowania
- [x] Algorytm porównywania usłyszanego tekstu z załadowanym skryptem.
- [x] Obsługa "Fuzzy matching" (wybaczanie błędów).
- [x] Wykrywanie momentu triggera.

### Faza 4: Interfejs (GUI)
- [x] Główne okno aplikacji (CustomTkinter).
- [x] Wyświetlanie przewijanego tekstu (Zoptymalizowane tagowanie).

### Faza 5: Integracja OSC
- [x] Moduł wysyłający komendy do GrandMA3.
- [ ] Testy połączenia z konsolą (fizyczne/symulowane).

## 🐛 Znane Problemy / Uwagi
- Należy pamiętać o pobraniu modelu Vosk (ok. 50MB - 1GB) do folderu `model/` (ZROBIONE).
- Wymagane uruchomienie przez `py src/main_app.py` z katalogu głównego.
