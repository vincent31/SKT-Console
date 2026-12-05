from commands import Command, CommandError

def build_frame(command: Command, simvars: dict[str, int]) -> bytes:
    # The specification does not define an exact binary wire format.
    # This implementation uses UTF-8 text frames and substitutes a variable name by its SID.
    if command.name == "GET":
        return f"GET {sid(command.args[0], simvars)}".encode("utf-8")
    if command.name == "SET":
        return f"SET {sid(command.args[0], simvars)} {command.args[1]}".encode("utf-8")
    if command.name == "STATUS":
        return b"STA"
    if command.name == "INFO":
        return b"INFO"
    if command.name == "CONNECT":
        return b"CON"
    raise CommandError(f"Unsupported command: {command.name}")

def sid(name: str, simvars: dict[str, int]) -> int:
    key = name.upper()
    if key not in simvars:
        raise CommandError(f"Unknown simulator variable: {name}")
    return simvars[key]
