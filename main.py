import argparse
from modules.parser import parse_ducky
from modules.simulator import simulate
from modules.detector import analyze
from modules.reporter import write_report

def main():
    ap = argparse.ArgumentParser(prog="hid-redteam-lab")
    ap.add_argument("payload", help="Path to ducky-style payload (txt)")
    ap.add_argument("--report", default="report.md", help="Report output path (default: report.md)")
    ap.add_argument("--json", dest="json_out", default=None, help="Optional JSON report output path")
    ap.add_argument("--max-lines", type=int, default=2000, help="Safety limit for lines")
    args = ap.parse_args()

    with open(args.payload, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()

    commands = parse_ducky(text, max_lines=args.max_lines)
    sim = simulate(commands)
    findings = analyze(commands, sim)

    write_report(
        payload_path=args.payload,
        commands=commands,
        simulation=sim,
        findings=findings,
        out_path=args.report,
        json_out_path=args.json_out
    )

    print(f"[+] Parsed commands: {len(commands)}")
    print(f"[+] Simulation steps: {len(sim['steps'])}")
    print(f"[+] Findings: {len(findings['flags'])} flags, risk={findings['risk_level']}")
    print(f"[+] Report written: {args.report}")
    if args.json_out:
        print(f"[+] JSON written: {args.json_out}")

if __name__ == "__main__":
    main()
