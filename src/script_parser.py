import re
from typing import List, Dict, Optional

class ScriptParser:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.script_data: List[Dict] = []

    def load_script(self):
        """
        Wczytuje plik tekstowy i parsuje go na strukturę danych.
        Ignoruje puste linie.
        Łączy linie tekstu w bloki, aż napotka komendę [CUE ...].
        """
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except FileNotFoundError:
            print(f"Błąd: Nie znaleziono pliku {self.filepath}")
            return []

        parsed_script = []
        current_text_block = []
        
        # Regex do wykrywania linii z komendą CUE
        # Szuka wzorca: [CUE ...identyfikator...] "komenda osc"
        # Przykłady:
        # [CUE 101] "Go Sequence 1"
        # [CUE Spot] "Go +"
        cue_pattern = re.compile(r"\[CUE\s+(.*?)\]\s*[\"'](.*?)[\"']", re.IGNORECASE)

        for line in lines:
            line = line.strip()
            if not line:
                continue

            match = cue_pattern.match(line)
            if match:
                # Znaleziono cue. Zapisujemy dotychczasowy blok tekstu i komendę.
                cue_id = match.group(1)
                osc_command = match.group(2)
                
                # Łączymy zebrany tekst w jeden string
                text_content = " ".join(current_text_block)
                
                entry = {
                    "type": "cue",
                    "text": text_content,       # Tekst, który ma paść PRZED cue
                    "cue_id": cue_id,           # Identyfikator cue (dla operatora)
                    "osc_command": osc_command, # Komenda do wysłania
                    "triggered": False          # Flaga czy już odpalono
                }
                parsed_script.append(entry)
                
                # Czyścimy bufor tekstu na następną sekcję
                current_text_block = []
            else:
                # To zwykła linia tekstu (dialog)
                # Opcjonalnie: Możemy usuwać nazwy postaci (np. "ROMEO: ")
                # Proste czyszczenie: usuwamy wszystko co kończy się dwukropkiem na początku linii
                # Ale na razie zostawmy surowy tekst, może się przydać operatorowi.
                current_text_block.append(line)

        # Jeśli coś zostało na końcu bez CUE (np. koniec sztuki)
        if current_text_block:
            text_content = " ".join(current_text_block)
            entry = {
                "type": "text_only",
                "text": text_content,
                "cue_id": None,
                "osc_command": None,
                "triggered": False
            }
            parsed_script.append(entry)

        self.script_data = parsed_script
        print(f"Załadowano {len(parsed_script)} sekcji skryptu.")
        return self.script_data

if __name__ == "__main__":
    # Szybki test
    parser = ScriptParser("../script_example.txt")
    data = parser.load_script()
    for item in data:
        print(f"--- SEKJA ---")
        print(f"TEKST: {item['text'][:50]}...") # Pokaż pierwsze 50 znaków
        if item['cue_id']:
            print(f"KOMENDA: [{item['cue_id']}] -> {item['osc_command']}")
