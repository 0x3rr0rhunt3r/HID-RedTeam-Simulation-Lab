from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Cmd:
    op: str
    arg: Optional[str]
    line_no: int
    raw: str

SUPPORTED = {
    "REM", "DELAY", "DEFAULT_DELAY",
    "STRING", "ENTER",
    "TAB", "ESC",
    "GUI", "CTRL", "ALT", "SHIFT",
}

def _normalize(line: str) -> str:
    return line.strip().replace("\r", "")

def parse_ducky(text: str, max_lines: int = 2000) -> List[Cmd]:
    lines = text.split("\n")
    if len(lines) > max_lines:
        raise ValueError(f"Too many lines ({len(lines)}). Safety limit is {max_lines}.")

    out: List[Cmd] = []
    for i, raw in enumerate(lines, start=1):
        line = _normalize(raw)
        if not line:
            continue

        if line.upper().startswith("REM "):
            out.append(Cmd(op="REM", arg=line[4:], line_no=i, raw=raw))
            continue
        if line.upper() == "REM":
            out.append(Cmd(op="REM", arg="", line_no=i, raw=raw))
            continue

        parts = line.split(" ", 1)
        op = parts[0].upper()
        arg = parts[1] if len(parts) == 2 else None

        if op not in SUPPORTED:
            out.append(Cmd(op="UNKNOWN", arg=line, line_no=i, raw=raw))
            continue

        out.append(Cmd(op=op, arg=arg, line_no=i, raw=raw))

    return out
