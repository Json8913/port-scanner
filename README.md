# Port Scanner

[![Tests](https://github.com/Json8913/port-scanner/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/Json8913/port-scanner/actions/workflows/checks.yml)

I built a Python TCP connect scanner for loopback and private IP addresses. It reports open ports and looks up their names in the local service database. Use it only on systems you own or have permission to scan.

## Run it

Requires Python 3.10+.

```sh
python3 port_scanner.py 127.0.0.1 --ports 1-1024
```

Add `--json` for JSON output. Each run is limited to 4,096 ports. For the desktop app, run `python3 gui.py`.

## Example

![Loopback scan with a local HTTP listener](screenshots/port-scanner-demo.png)

The demo scanned five loopback ports while a temporary HTTP server listened on port 8765.

## What I'd improve

Report connection refusals separately from timeouts. I'd also add a cancel button to the desktop app.
