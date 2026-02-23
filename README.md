# Theatre Prompter

System automatycznego wyzwalania kolejek (Cues) w konsolecie oświetleniowej GrandMA3 na podstawie rozpoznawania mowy (STT) aktorów w czasie rzeczywistym.

## Funkcje
- Offline STT (Vosk) - brak opóźnień sieciowych, prywatność.
- Integracja z GrandMA3 przez OSC (Open Sound Control).
- GUI dla operatora z podglądem skryptu i statusu.
- Rozmyte dopasowywanie tekstu (fuzzy logic), aby ignorować drobne pomyłki aktorów.

## Wymagania
- Python 3.x
- Model językowy Vosk (należy pobrać oddzielnie)
