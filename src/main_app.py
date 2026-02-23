import tkinter as tk
import customtkinter as ctk
import threading
import queue
import sounddevice as sd
import json
import os
from vosk import Model, KaldiRecognizer
from script_parser import ScriptParser
from script_matcher import ScriptMatcher
from ma3_client import MA3Client

# Ustawienia wizualne
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class TheatrePrompterApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Konfiguracja okna (połowa ekranu)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        self.title("Theatre Prompter - GrandMA3 Auto-Cue")
        self.geometry(f"{int(screen_width/2)}x{int(screen_height-100)}+0+0")

        # Inicjalizacja komponentów logicznych
        self.script_parser = ScriptParser(os.path.join(os.path.dirname(__file__), "..", "script_example.txt"))
        self.script_data = self.script_parser.load_script()
        self.matcher = ScriptMatcher(self.script_data)
        self.ma3 = MA3Client(ip="127.0.0.1", port=8000)
        
        self.audio_queue = queue.Queue()
        self.is_running = True
        self.is_armed = False # Czy system ma faktycznie wysyłać komendy do MA3

        self.setup_ui()
        
        # Uruchomienie wątku audio
        self.audio_thread = threading.Thread(target=self.run_audio_engine, daemon=True)
        self.audio_thread.start()

    def setup_ui(self):
        # Panel górny - Status i Konfiguracja
        self.top_panel = ctk.CTkFrame(self)
        self.top_panel.pack(fill="x", padx=10, pady=5)

        # Status
        self.status_label = ctk.CTkLabel(self.top_panel, text="STATUS: ŁADOWANIE MODELU...", text_color="yellow")
        self.status_label.pack(side="left", padx=10)

        # Konfiguracja połączenia
        self.ip_entry = ctk.CTkEntry(self.top_panel, placeholder_text="IP MA3", width=120)
        self.ip_entry.insert(0, "127.0.0.1")
        self.ip_entry.pack(side="left", padx=5)

        self.port_entry = ctk.CTkEntry(self.top_panel, placeholder_text="Port", width=60)
        self.port_entry.insert(0, "8000")
        self.port_entry.pack(side="left", padx=5)

        self.update_conn_button = ctk.CTkButton(self.top_panel, text="Update OSC", width=80, command=self.update_connection)
        self.update_conn_button.pack(side="left", padx=5)

        # Uzbrojenie systemu
        self.arm_button = ctk.CTkButton(self.top_panel, text="ARM SYSTEM", fg_color="red", command=self.toggle_arm)
        self.arm_button.pack(side="right", padx=10, pady=5)

        # Panel środkowy - Skrypt
        self.script_view = ctk.CTkTextbox(self, font=("Arial", 18), state="disabled")
        self.script_view.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Initial population
        self.populate_script_text()
        self.update_script_highlighting()

        # Panel dolny - Następny Cue
        self.bottom_panel = ctk.CTkFrame(self, fg_color="#1a1a1a")
        self.bottom_panel.pack(fill="x", padx=10, pady=10)

        self.next_cue_label = ctk.CTkLabel(self.bottom_panel, text="NASTĘPNY CUE: ---", font=("Arial", 24, "bold"), text_color="#3498db")
        self.next_cue_label.pack(pady=10)

        self.heard_text_label = ctk.CTkLabel(self, text="Słyszę: ...", font=("Arial", 14, "italic"), text_color="gray")
        self.heard_text_label.pack(pady=5)

    def update_connection(self):
        new_ip = self.ip_entry.get()
        try:
            new_port = int(self.port_entry.get())
            self.ma3 = MA3Client(ip=new_ip, port=new_port)
            print(f"Zaktualizowano połączenie: {new_ip}:{new_port}")
            # Wizualny feedback
            self.update_conn_button.configure(fg_color="green")
            self.after(1000, lambda: self.update_conn_button.configure(fg_color=["#3a7ebf", "#1f538d"]))
        except ValueError:
            print("Błąd: Port musi być liczbą!")
            self.update_conn_button.configure(fg_color="red")

    def populate_script_text(self):
        self.script_view.configure(state="normal")
        self.script_view.delete("1.0", "end")
        for item in self.script_data:
            prefix = "[CUE] " if item['type'] == 'cue' else ""
            line = f"{prefix}{item['text']}\n"
            self.script_view.insert("end", line)
        self.script_view.configure(state="disabled")

    def toggle_arm(self):
        self.is_armed = not self.is_armed
        if self.is_armed:
            self.arm_button.configure(text="SYSTEM ARMED", fg_color="green")
        else:
            self.arm_button.configure(text="ARM SYSTEM", fg_color="red")

    def update_script_highlighting(self):
        # Usunięcie starych tagów
        self.script_view.tag_remove("past", "1.0", "end")
        self.script_view.tag_remove("current", "1.0", "end")
        
        current_idx = self.matcher.current_index
        
        # Tagowanie przeszłości
        if current_idx > 0:
            self.script_view.tag_add("past", "1.0", f"{current_idx + 1}.0")
            
        # Tagowanie aktualnej linii
        self.script_view.tag_add("current", f"{current_idx + 1}.0", f"{current_idx + 1}.end")
        
        self.script_view.tag_config("past", foreground="gray")
        self.script_view.tag_config("current", foreground="orange")
        
        # Scrollowanie
        self.script_view.see(f"{current_idx + 1}.0")

    def run_audio_engine(self):
        # Załadowanie modelu (może trwać)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(script_dir, "..", "model")
        
        try:
            model = Model(model_path)
            rec = KaldiRecognizer(model, 16000)
            self.status_label.configure(text="STATUS: GOTOWY", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"BŁĄD MODELU: {e}", text_color="red")
            return

        def callback(indata, frames, time, status):
            self.audio_queue.put(bytes(indata))

        with sd.RawInputStream(samplerate=16000, blocksize=8000, device=None,
                               dtype='int16', channels=1, callback=callback):
            while self.is_running:
                data = self.audio_queue.get()
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    text = result.get('text', '')
                    if text:
                        self.process_heard_text(text)

    def process_heard_text(self, text):
        self.heard_text_label.configure(text=f"Słyszę: {text}")
        
        # Szukaj dopasowania w skrypcie
        matched_item = self.matcher.check_text(text)
        
        if matched_item:
            # Aktualizuj UI
            self.update_script_highlighting()
            
            # Jeśli system jest uzbrojony i to jest Cue - wyślij do MA3
            if self.is_armed and matched_item['type'] == 'cue':
                self.ma3.send_cmd(matched_item['osc_command'])
                self.next_cue_label.configure(text=f"ODPALONO: {matched_item['cue_id']}", text_color="green")
            
            # Pokaż następny spodziewany Cue
            self.update_next_cue_info()

    def update_next_cue_info(self):
        for i in range(self.matcher.current_index, len(self.script_data)):
            item = self.script_data[i]
            if item['type'] == 'cue':
                self.next_cue_label.configure(text=f"NASTĘPNY CUE: {item['cue_id']} (po: {item['text'][:30]}...)", text_color="#3498db")
                return
        self.next_cue_label.configure(text="KONIEC KOLEJEK")

if __name__ == "__main__":
    app = TheatrePrompterApp()
    app.mainloop()
