# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

PyQt5 desktop ground station for the Tulpar team's Model Satellite (Model Uydu) competition, team no. 295272. It receives binary telemetry over a serial port, visualizes it live and logs it to CSV. Targets Windows. UI text, comments, README and commit messages are in Turkish.

"2026" in code comments refers to the 2026 competition specification (şartname), which the packet format, table columns and ARAS rules follow.

## Commands

```bash
conda env create -f environment.yml
conda activate tulpar-yer-istasyonu
python main.py                  # run from the repo root: ui/, assets/, csv_logs/ and map.html are cwd-relative
python mock_satellite_bin.py    # simulated satellite on TCP 127.0.0.1:5000, 1 packet/s
```

To run without hardware, start the mock first, then connect with `127.0.0.1:5000` in the port field. The mock accepts a single connection, so restart it before reconnecting. TCP exists only for this development use; the competition link is serial.

Python, PyQt5 and PyQtWebEngine versions are pinned for Qt compatibility; don't bump them casually.

There are no tests or linter. `core/parser.py` and `mock_satellite_bin.py` don't import Qt, so the packet format can be checked without the GUI:

```bash
python -c "from mock_satellite_bin import generate_packet as g; from core.parser import parse_packet as p; print(p(g(5)))"
```

## Architecture

Data flow: `SerialReader` (QThread; frames the byte stream) → `data_received` signal → `MainWindow.process_telemetry_line` → `parse_packet` → a 17-element `row` list → ARAS evaluation, table, CSV, attitude, map, graphs (last 30 rows).

- `app/main_window.py` owns all state. Most `core/` modules are free functions that take the `MainWindow` instance (as `self` or `instance`) and read or set its attributes directly.
- Widgets come from `ui/main_widget.ui` through `uic.loadUi`, so their `objectName`s are the attributes used in Python. Renaming one in Qt Designer breaks code that only fails at runtime. Some names are legacy: `iot_temp_plot` shows pitch/roll/yaw.
- A port string containing `:` selects TCP in `SerialReader`; anything else is opened as a serial port.

### Changing the packet format

Packets are 70 bytes, little-endian (so the `0xABCD` header is `CD AB` on the wire). Byte 2 is the total length, and the last byte is the XOR of all preceding bytes. These must change together:

- `format_str`, the `unpacked[...]` indices and the minimum length in `core/parser.py`
- `format_str` and `values` in `mock_satellite_bin.py`
- `telemetry_headers` and `row` in `app/main_window.py`
- positional `row[n]` indices in `core/graphs.py` and `core/aras.py`

## Behavior that is easy to misread

- `self.timer` belongs to the camera (`core/camera.py`); the connection clock is `self.connection_timer`.
- Telecommands are sent as 6 raw ASCII bytes (e.g. `1R0G2B`) with no framing or CRC. `SerialReader.send` only queues them; the reader thread does the writing. The table and CSV show the `RHRHRH` reported in the packet, not the last command sent. The mock echoes received commands there.
- The displayed error code is computed by `evaluate_aras_status`, left to right: descent speed outside 8–10 m/s, no GPS (lat or lon is 0), separation failed, emergency chute active. The last two come from the packet's `HATA` byte via the masks in `core/parser.py`. That bit layout is an assumption not yet confirmed against the satellite firmware.
- The mock randomizes descent speed between 6 and 14 m/s, so an intermittent first ARAS bit is expected.
