from dataclasses import dataclass

ALIASES = {"get": "GET", "set": "SET", "status": "STATUS", "sta": "STATUS", "info": "INFO", "connect": "CONNECT", "con": "CONNECT"}

@dataclass(frozen=True)
class Command:
    name: str
    args: tuple[str, ...]

class CommandError(ValueError):
    pass

def parse_command(line: str) -> Command:
    parts = line.strip().split()
    if not parts:
        raise CommandError("Empty command")
    key = parts[0].lower()
    if key not in ALIASES:
        raise CommandError(f"Unknown command: {parts[0]}")
    name = ALIASES[key]
    args = tuple(parts[1:])
    if name == "GET" and len(args) != 1:
        raise CommandError("Usage: get <variable>")
    if name == "SET" and len(args) != 2:
        raise CommandError("Usage: set <variable> <value>")
    if name == "SET":
        try:
            float(args[1])
        except ValueError as exc:
            raise CommandError("SET value must be an integer or floating-point number") from exc
    if name in {"STATUS", "INFO", "CONNECT"} and args:
        raise CommandError(f"Usage: {key}")
    return Command(name, args)
