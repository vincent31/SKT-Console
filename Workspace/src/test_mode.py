class TestServer:
    def exchange(self, payload: bytes) -> str:
        text = payload.decode("utf-8", errors="replace")
        parts = text.split()
        if not parts:
            return "ERR empty frame"
        if parts[0] == "GET" and len(parts) == 2:
            return f"OK SID={parts[1]} VALUE=0"
        if parts[0] == "SET" and len(parts) == 3:
            return f"OK SID={parts[1]} VALUE={parts[2]}"
        if parts[0] == "STA":
            return "OK STATUS TEST_MODE"
        if parts[0] == "INFO":
            return "OK FSK-Console simulated server"
        if parts[0] == "CON":
            return "OK CONNECTED TEST_MODE"
        return f"ERR unsupported frame: {text}"
