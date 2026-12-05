import socket

class UdpClient:
    def __init__(self, host: str, port: int, timeout: float = 1.0):
        self.address = (host, port)
        self.timeout = timeout

    def exchange(self, payload: bytes) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(self.timeout)
            sock.sendto(payload, self.address)
            data, _ = sock.recvfrom(65535)
            return data.decode("utf-8", errors="replace")

    def probe(self) -> bool:
        try:
            response = self.exchange(b"CON")
            return bool(response.strip())
        except OSError:
            return False
