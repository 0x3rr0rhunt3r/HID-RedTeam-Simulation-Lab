from typing import Dict, List
from .parser import Cmd

def simulate(commands: List[Cmd]) -> Dict:
    steps = []
    default_delay = 0
    total_delay_ms = 0

    for c in commands:
        if c.op == "DEFAULT_DELAY" and c.arg:
            try:
                default_delay = int(c.arg.strip())
            except ValueError:
                steps.append({"type": "warn", "msg": f"Line {c.line_no}: bad DEFAULT_DELAY '{c.arg}'"})
            continue

        if c.op == "DELAY" and c.arg:
            try:
                d = int(c.arg.strip())
                total_delay_ms += max(d, 0)
                steps.append({"type": "delay", "ms": d, "line": c.line_no})
            except ValueError:
                steps.append({"type": "warn", "msg": f"Line {c.line_no}: bad DELAY '{c.arg}'"})
            continue

        if c.op == "STRING":
            text = c.arg or ""
            steps.append({"type": "type", "text": text, "line": c.line_no})
            if default_delay:
                total_delay_ms += default_delay
                steps.append({"type": "delay", "ms": default_delay, "line": c.line_no, "note": "DEFAULT_DELAY"})
            continue

        if c.op in ("ENTER", "TAB", "ESC"):
            steps.append({"type": "key", "key": c.op, "line": c.line_no})
            if default_delay:
                total_delay_ms += default_delay
                steps.append({"type": "delay", "ms": default_delay, "line": c.line_no, "note": "DEFAULT_DELAY"})
            continue

        if c.op in ("GUI", "CTRL", "ALT", "SHIFT"):
            combo = (c.op + " " + (c.arg or "")).strip()
            steps.append({"type": "combo", "combo": combo, "line": c.line_no})
            if default_delay:
                total_delay_ms += default_delay
                steps.append({"type": "delay", "ms": default_delay, "line": c.line_no, "note": "DEFAULT_DELAY"})
            continue

        if c.op == "REM":
            steps.append({"type": "comment", "text": c.arg or "", "line": c.line_no})
            continue

        if c.op == "UNKNOWN":
            steps.append({"type": "unknown", "text": c.arg or "", "line": c.line_no})

    return {
        "default_delay_ms": default_delay,
        "total_delay_ms": total_delay_ms,
        "steps": steps,
    }
