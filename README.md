# HID Red Team Simulation Lab (CLI)

Educational CLI tool that parses a ducky-style script and **simulates** the steps.
It **does not** perform real keystroke injection.

## Features
- Parse basic commands: `DELAY`, `DEFAULT_DELAY`, `STRING`, `ENTER`, `TAB`, `ESC`, `GUI/CTRL/ALT/SHIFT <key>`
- Simulation output + heuristic analysis
- Markdown report (and optional JSON export)

## Run
```bash
python3 main.py payloads/sample.txt --report report.md --json report.json

