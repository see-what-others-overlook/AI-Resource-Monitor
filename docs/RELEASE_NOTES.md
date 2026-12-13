# AI Resource Monitor v0.1.0 — Development Preview

The first public release from AI Orchestrator Lab introduces local-first resource telemetry for AI workloads on Apple Silicon. It helps users observe memory pressure, swap growth, CPU activity, and optional GPU, temperature, and fan telemetry, with advisory alerts and a read-only local API.

- MIT-licensed standalone source code; no proprietary orchestrator core.
- Browser dashboard and privacy-filtered JSON reports.
- 25 automated tests passed in the Linux build environment; dashboard exercised with synthetic demo data.
- Physical Mac sensor accuracy and hardware compatibility are not yet independently validated.
- Advisory only: no automatic fan control, workload throttling, process termination, or guaranteed hardware protection.

Developed through a human-supervised AI-assisted workflow. ChatGPT contributed to implementation, testing, and documentation. Future versions aim to add reviewed, model-specific workload control.
