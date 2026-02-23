from pythonosc import udp_client
import time

class MA3Client:
    def __init__(self, ip="127.0.0.1", port=8000):
        self.ip = ip
        self.port = port
        self.client = udp_client.SimpleUDPClient(self.ip, self.port)

    def send_cmd(self, command: str):
        """
        Wysyła komendę tekstową do MA3.
        W MA3 należy skonfigurować OSC tak, aby dany adres (np. /cmd) 
        był interpretowany jako komenda CLI.
        """
        print(f'OSC SEND -> {self.ip}:{self.port} -> /cmd "{command}"')
        try:
            self.client.send_message("/cmd", command)
        except Exception as e:
            print(f"Błąd wysyłania OSC: {e}")

if __name__ == "__main__":
    # Test
    client = MA3Client()
    client.send_cmd("Go+ Sequence 1")
