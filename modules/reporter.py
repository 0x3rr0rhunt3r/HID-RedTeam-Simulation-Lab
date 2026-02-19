import json
from datetime import datetime
from typing import Dict, List
from .parser import Cmd

def write_report(payload_path: str, commands: List[Cmd], simulation: Dict, findings: Dict, out_path: str, json_out_path: str | None):
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

    lines = []
    lines.append("# HID Red Team Simulation Lab Report")
    lines.append("")
    lines.append(f"- Payload: `{payload_path}`")
    lines.append(f"- Generated: {now}")
    lines.append(f"- Risk (educational): **{findings['risk_level']}** (score={findings['score']})")
    lines.append("")
    lines.append("## Summary")
    lines.append(f"- Commands parsed: {len(commands)}")
    lines.append(f"- Steps simulated: {len(simulation['steps'])}")
    lines.append(f"- Typed characters: {findings['typed_chars']}")
    lines.append(f"- Estimated typing speed: {findings['chars_per_sec']:.1f} chars/sec (heuristic)")
    lines.append("")
    lines.append("## Flags")
    if findings["flags"]:
        for f in findings["flags"]:
            lines.append(f"- [{f['level'].upper()}] {f['msg']}")
    else:
        lines.append("- No flags.")
    lines.append("")
    lines.append("## Simulated Steps (first 40)")
    lines.append("")
    for step in simulation["steps"][:40]:
        if step["type"] == "delay":
            note = f" ({step.get('note')})" if step.get("note") else ""
            lines.append(f"- Line {step.get('line','?')}: WAIT {step['ms']}ms{note}")
        elif step["type"] == "type":
            lines.append(f"- Line {step.get('line','?')}: TYPE `{step['text']}`")
        elif step["type"] == "key":
            lines.append(f"- Line {step.get('line','?')}: KEY {step['key']}")
        elif step["type"] == "combo":
            lines.append(f"- Line {step.get('line','?')}: COMBO `{step['combo']}`")
        elif step["type"] == "unknown":
            lines.append(f"- Line {step.get('line','?')}: UNKNOWN `{step['text']}`")
        elif step["type"] == "warn":
            lines.append(f"- WARN: {step['msg']}")
        elif step["type"] == "comment":
            lines.append(f"- Line {step.get('line','?')}: REM {step['text']}")
    lines.append("")
    lines.append("## Notes")
    lines.append("- This project **does not perform real keystroke injection**. It parses and simulates payload logic for training & analysis.")
    lines.append("- Use only in a controlled lab/VM and with explicit permission.")
    lines.append("")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    if json_out_path:
        blob = {
            "payload": payload_path,
            "generated_utc": now,
            "risk_level": findings["risk_level"],
            "score": findings["score"],
            "flags": findings["flags"],
            "commands_parsed": len(commands),
            "steps": simulation["steps"],
            "metrics": {
                "typed_chars": findings["typed_chars"],
                "chars_per_sec": findings["chars_per_sec"],
                "default_delay_ms": simulation["default_delay_ms"],
                "total_delay_ms": simulation["total_delay_ms"],
            },
        }
        with open(json_out_path, "w", encoding="utf-8") as f:
            json.dump(blob, f, indent=2, ensure_ascii=False)
