from typing import Dict, List
from .parser import Cmd

SUSPICIOUS_PATTERNS = [
    ("GUI r", "Common 'run dialog' pattern"),
    ("CTRL ALT", "Common admin/security dialog pattern"),
]

def analyze(commands: List[Cmd], simulation: Dict) -> Dict:
    flags = []
    unknown = [c for c in commands if c.op == "UNKNOWN"]
    if unknown:
        flags.append({"level": "info", "msg": f"{len(unknown)} unknown command(s) found (parser left as UNKNOWN)."})

    typed_chars = 0
    for step in simulation["steps"]:
        if step["type"] == "type":
            typed_chars += len(step["text"])

    total_delay = max(simulation["total_delay_ms"], 1)
    cps = (typed_chars / (total_delay / 1000.0))

    if typed_chars >= 80 and cps > 40:
        flags.append({"level": "warn", "msg": f"High-speed typing heuristic: ~{cps:.1f} chars/sec with {typed_chars} chars."})

    for step in simulation["steps"]:
        if step["type"] == "combo":
            combo = step["combo"].upper().strip()
            for pat, desc in SUSPICIOUS_PATTERNS:
                if combo.startswith(pat):
                    flags.append({"level": "warn", "msg": f"Suspicious combo '{step['combo']}' (line {step['line']}): {desc}"})

    score = 0
    for f in flags:
        if f["level"] == "warn":
            score += 2
        elif f["level"] == "info":
            score += 1

    if score >= 6:
        risk = "High"
    elif score >= 3:
        risk = "Medium"
    else:
        risk = "Low"

    return {"risk_level": risk, "score": score, "flags": flags, "typed_chars": typed_chars, "chars_per_sec": cps}
