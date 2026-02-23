import os
import sys
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import json

# Konfiguracja
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, "..", "model")
SAMPLE_RATE = 16000

print(f"Szukam modelu w: {os.path.abspath(MODEL_PATH)}")

if not os.path.exists(MODEL_PATH):
    print("BŁĄD: Nie znaleziono folderu 'model'.")
    print("Pobierz model ze strony https://alphacephei.com/vosk/models")
    print("Rozpakuj go i nazwij folder 'model', a następnie umieść w katalogu theatre_prompter.")
    sys.exit(1)

print("Model znaleziony. Ładowanie... (to może chwilę potrwać)")
try:
    model = Model(MODEL_PATH)
except Exception as e:
    print(f"BŁĄD podczas ładowania modelu: {e}")
    sys.exit(1)

print("Model załadowany pomyślnie!")

# Kolejka do przekazywania danych audio
q = queue.Queue()

def audio_callback(indata, frames, time, status):
    """Callback wywoływany przez sounddevice dla każdego bloku audio"""
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

print("\n--- ROZPOCZYNAM NASŁUCHIWANIE ---")
print("Mów do mikrofonu (naciśnij Ctrl+C aby zakończyć)...")

try:
    # Uruchomienie strumienia audio
    with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000, device=None,
                           dtype='int16', channels=1, callback=audio_callback):
        rec = KaldiRecognizer(model, SAMPLE_RATE)
        
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                # Pełne rozpoznane zdanie
                result = json.loads(rec.Result())
                text = result.get('text', '')
                if text:
                    print(f"USŁYSZANO: {text}")
            else:
                # Częściowy wynik (w trakcie mówienia)
                partial = json.loads(rec.PartialResult())
                # print(f"Partial: {partial.get('partial', '')}")
except KeyboardInterrupt:
    print("\nZakończono test.")
except Exception as e:
    print(f"\nWystąpił błąd: {e}")
