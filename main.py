import argparse
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from modules.parser import parse_ducky
from modules.simulator import simulate
from modules.detector import analyze
from modules.reporter import write_report

console = Console()

def print_summary(payload_path, commands, sim, findings, report_path, json_path):
    risk = findings["risk_level"]
    risk_color = {"Low": "green", "Medium": "yellow", "High": "red"}.get(risk, "white")

    console.print(Panel.fit(
        f"[bold]HID Red Team Simulation Lab[/bold]\n"
        f"[dim]Payload:[/dim] [cyan]{payload_path}[/cyan]\n"
        f"[dim]Risk:[/dim] [{risk_color}][bold]{risk}[/{risk_color}][bold] (score={findings['score']})[/bold]\n"
        f"[dim]Report:[/dim] [magenta]{report_path}[/magenta]"
        + (f"\n[dim]JSON:[/dim] [magenta]{json_path}[/magenta]" if json_path else ""),
        title="Run Result",
        border_style=risk_color
    ))

    t = Table(title="Quick Stats", box=box.SIMPLE, show_header=True, header_style="bold")
    t.add_column("Metric", style="dim")
    t.add_column("Value", justify="right")
    t.add_row("Commands parsed", str(len(commands)))
    t.add_row("Simulation steps", str(len(sim["steps"])))
    t.add_row("Typed characters", str(findings["typed_chars"]))
    t.add_row("Typing speed (heuristic)", f"{findings['chars_per_sec']:.1f} chars/sec")
    t.add_row("Total delay", f"{sim['total_delay_ms']} ms")
    console.print(t)

    if findings["flags"]:
        ft = Table(title="Flags", box=box.SIMPLE, show_header=True, header_style="bold")
        ft.add_column("Level", justify="center")
        ft.add_column("Message")
        for f in findings["flags"]:
            lvl = f["level"].upper()
            color = {"WARN": "yellow", "INFO": "cyan", "ERROR": "red"}.get(lvl, "white")
            ft.add_row(f"[{color}]{lvl}[/{color}]", f["msg"])
        console.print(ft)
    else:
        console.print("[green][bold]No flags detected.[/bold][/green]")

def main():
    ap = argparse.ArgumentParser(prog="hid-redteam-lab")
    ap.add_argument("payload", help="Path to ducky-style payload (txt)")
    ap.add_argument("--report", default="report.md", help="Report output path (default: report.md)")
    ap.add_argument("--json", dest="json_out", default=None, help="Optional JSON report output path")
    ap.add_argument("--max-lines", type=int, default=2000, help="Safety limit for lines")
    ap.add_argument("--show-steps", type=int, default=0, help="Print first N simulated steps")
    args = ap.parse_args()

    try:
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

        print_summary(args.payload, commands, sim, findings, args.report, args.json_out)

        if args.show_steps and args.show_steps > 0:
            console.print(Panel.fit(f"[bold]First {args.show_steps} simulated steps[/bold]", border_style="blue"))
            for step in sim["steps"][:args.show_steps]:
                if step["type"] == "delay":
                    note = f" ({step.get('note')})" if step.get("note") else ""
                    console.print(f"[dim]Line {step.get('line','?')}[/dim] [blue]WAIT[/blue] {step['ms']}ms{note}")
                elif step["type"] == "type":
                    console.print(f"[dim]Line {step.get('line','?')}[/dim] [green]TYPE[/green] {step['text']}")
                elif step["type"] == "key":
                    console.print(f"[dim]Line {step.get('line','?')}[/dim] [magenta]KEY[/magenta] {step['key']}")
                elif step["type"] == "combo":
                    console.print(f"[dim]Line {step.get('line','?')}[/dim] [yellow]COMBO[/yellow] {step['combo']}")
                elif step["type"] == "unknown":
                    console.print(f"[dim]Line {step.get('line','?')}[/dim] [red]UNKNOWN[/red] {step['text']}")
                elif step["type"] == "warn":
                    console.print(f"[yellow]WARN[/yellow] {step['msg']}")
                elif step["type"] == "comment":
                    console.print(f"[dim]Line {step.get('line','?')}[/dim] [cyan]REM[/cyan] {step['text']}")

    except Exception as e:
        console.print(Panel.fit(f"[red][bold]Error:[/bold][/red] {e}", title="Failed", border_style="red"))
        raise

if __name__ == "__main__":
    main()
