from pythonosc import dispatcher
from pythonosc import osc_server

def print_handler(address, *args):
    print(f"Otrzymano OSC: {address} -> {args}")

if __name__ == "__main__":
    ip = "127.0.0.1"
    port = 8000
    
    dispatcher = dispatcher.Dispatcher()
    dispatcher.map("/cmd", print_handler)
    dispatcher.set_default_map(print_handler)

    print(f"Monitor OSC uruchomiony na {ip}:{port}...")
    print("Czekam na komendy z Theatre Prompter (użyj Ctrl+C aby wyjść)...")
    
    server = osc_server.BlockingOSCUDPServer((ip, port), dispatcher)
    server.serve_forever()
