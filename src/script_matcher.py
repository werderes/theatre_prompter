from thefuzz import fuzz
from typing import List, Dict, Optional

class ScriptMatcher:
    def __init__(self, script_data: List[Dict]):
        self.script_data = script_data
        self.current_index = 0
        self.threshold = 70  # Próg podobieństwa (0-100)

    def check_text(self, heard_text: str) -> Optional[Dict]:
        """
        Sprawdza czy usłyszany tekst pasuje do aktualnej lub kilku następnych sekcji.
        Zwraca dane Cue, jeśli wykryto dopasowanie.
        """
        if self.current_index >= len(self.script_data):
            return None

        heard_text = heard_text.lower().strip()
        if not heard_text:
            return None

        # Sprawdzamy aktualną sekcję i 1 następną (na wypadek gdyby aktor coś pominął)
        look_ahead = 2
        for i in range(self.current_index, min(self.current_index + look_ahead, len(self.script_data))):
            target_text = self.script_data[i]['text'].lower().strip()
            
            # Jeśli usłyszany fragment jest w tekście docelowym 
            # LUB podobieństwo fuzzy jest wysokie
            ratio = fuzz.partial_ratio(heard_text, target_text)
            
            if ratio >= self.threshold:
                matched_item = self.script_data[i]
                
                # Jeśli to była sekcja z Cue i nie została jeszcze odpalona
                if matched_item['type'] == 'cue' and not matched_item['triggered']:
                    self.current_index = i + 1
                    return matched_item
                
                # Jeśli to tylko tekst, przesuwamy indeks dalej
                self.current_index = i + 1
        
        return None

    def get_next_expected_text(self):
        if self.current_index < len(self.script_data):
            return self.script_data[self.current_index]['text']
        return "KONIEC SKRYPTU"
