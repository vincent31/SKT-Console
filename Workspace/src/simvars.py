import re
from pathlib import Path

LINE_RE = re.compile(r"^\s*\[([^]]+)\]\s*=\s*\[([^]]+)\]\s*$")

def load_simvars(path: Path) -> dict[str, int]:
    result: dict[str, int] = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        match = LINE_RE.match(line)
        if not match:
            raise ValueError(f"Invalid simvar line {number}: {raw}")
        name, sid = match.groups()
        result[name.upper()] = int(sid)
    return result
