# Validation report — v0.1.0

Test environment: Linux x86_64, Python 3.13.5. Physical Apple Silicon/macOS unavailable in the build environment.

- 25 automated unit/integration tests: PASS (3.059 seconds in initial run).
- Real local HTTP server: authenticated read, unauthorized rejection, Host validation, history and write rejection tested.
- Chromium browser rendering test with synthetic demo data via a test bridge to the actual HTTP API (direct loopback navigation was blocked by the build environment browser policy): six metric cards, visible demo label, process table, history, JSON download with removed process records, no JavaScript errors.
- Mac sensor accuracy, optional macmon command execution on Mac, and live hardware compatibility: NOT TESTED.
- No fan changes, load generation, process termination or model manipulation performed.

Reproduce Python checks: `python3 -B -m unittest discover -s tests -v`.
The dashboard screenshot is from the actual dashboard rendered in Chromium with the live demo API bridged by the test harness, not a physical sensor reading.
