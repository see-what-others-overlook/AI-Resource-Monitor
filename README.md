# AI Resource Monitor

**Local-first AI workload telemetry and adaptive resource advisory for Apple Silicon.**

An independent open-source product developed for AI Orchestrator Lab. The proprietary orchestrator core is not included. This is an early development preview (v0.1.0), not a certified hardware protection system.

## Why This Project Was Created

When developing complex software systems, high-performance computing solutions, and AI-powered applications, it is essential to consider the physical capabilities of the hardware.

Excessive resource consumption can negatively affect system stability, computational efficiency, and hardware operating conditions.

**AI Resource Monitor** is a tool designed to integrate hardware resource monitoring directly into the architecture of software applications.

The fundamental idea is not to limit performance, but to achieve maximum efficiency within defined operating parameters.

## Beyond Visual Monitoring

When developing complex technical systems, we should no longer need to constantly watch charts, manually check hardware metrics, or rely solely on visual monitoring to determine acceptable workloads.

Humans need visual interfaces.

Software needs accurate data, mathematical relationships, measurable parameters, and clearly defined operating rules.

Use this source code as a foundation for integrating hardware resource monitoring into your own software products.

Define your own operational boundaries:

- Acceptable computational workloads.
- Memory usage limits.
- Temperature thresholds.
- Power consumption limits.
- CPU and GPU performance parameters.
- Cooling policies.
- Workload adaptation conditions.
- Protective shutdown conditions.

Software should be designed to respect established boundaries and adapt its computational processes to the capabilities of the hardware.

The objective is not simply to stop a process when a critical threshold is reached, but to develop mechanisms that allow it to continue operating as efficiently as possible within defined limits.

## Give This Code to Your AI

Download the source code and send it to the AI models that consume tokens — in other words, your money.

**HA HA HA!**

Ask them to analyze the architecture and adapt the code to your hardware, operating system, and technical requirements.

Use it when developing, testing, and optimizing complex software systems, resource-intensive applications, automated computing platforms, and engineering solutions.

Provide your AI with specific technical boundaries that the software you are developing must not exceed.

Ask it to implement workload adaptation, resource management, automated validation, and protective response mechanisms.

Do not make humans perform work that can be mathematically defined, programmatically measured, and automated.

The interface presented in this repository is merely a visual representation of the underlying system.

**The true value of this project lies not in its interface, but in its source code and its potential to serve as an engineering tool for building other software products.**

This initial release provides monitoring, structured telemetry, and advisory mechanisms. Active workload management and automatic enforcement of hardware limits require additional integration and hardware-specific testing.

## From Idea to Public Product

The creation of this software product is a practical experiment conducted within AI Orchestrator Lab.

Using my own AI orchestration workflow, I was able to move from the initial idea to a working software prototype and its public presentation in a relatively short amount of time.

Task organization, workflow design, and decision-making were carried out through a human-supervised orchestration process.

ChatGPT was used for implementation, software validation, technical presentation, and documentation preparation.

The core of my orchestrator remains proprietary and closed-source. However, independent software products are released as open-source projects so that other developers can freely study, adapt, and improve them.

**Your AI should understand not only what it needs to accomplish, but also the resources it is allowed to consume.**

**Hardware should not have to adapt to software. Software should adapt to the capabilities of the hardware.**

**Maximum performance does not mean maximum stress.**

*Build with intelligence. Automate responsibly. Respect the limits of your hardware.*

![Actual dashboard rendered in a browser test with synthetic demo data](screenshots/dashboard-demo.png)

## Features

- CPU activity, estimated unified memory use, kernel memory pressure, and allocated swap.
- Optional GPU activity, average chip temperature, and fan RPM via the independently installed [macmon](https://github.com/vladkens/macmon) CLI.
- Top 20 processes ranked by RSS, with heuristic AI executable identification; no command arguments or full paths.
- Live browser dashboard, bounded in-memory history (240 samples), JSON export without process names/PIDs.
- GREEN / YELLOW / RED / UNKNOWN advisory policy, with explicit missing-data handling.
- Local, read-only API for future orchestrator integration; no cloud requests, per-token costs, sudo, process signals, fan writes or model changes.

## Installation

Requires macOS and Python 3.10+ (if needed, install with `brew install python@3.12`). Apple Silicon is the intended platform; hardware validation is pending. No pip dependencies.

```sh
# Choose an installed Python 3.10+ interpreter (Python 3.12 is an example).
python3.12 -m venv .venv
source .venv/bin/activate
bash install.sh
bash run.sh
```

Optional: install macmon separately with `brew install macmon` to enable GPU, temperature and fan telemetry. Without it these fields are N/A. No dependencies are automatically installed. macmon is not bundled or modified.

Stop with Ctrl-C in the terminal. The server listens only on 127.0.0.1:8765; choose a different port with `bash run.sh --port 8766`. A session token is printed in the terminal. Do not share it. The browser served on loopback receives the token; this is not a security boundary against other software/users with local access. Do not expose the port to a network.

For synthetic testing on any platform with Python:

```sh
python3 -B -m arm.server --demo --open
python3 -B -m unittest discover -s tests -v
```

## API

`GET /api/v1/status` returns the latest snapshot; `GET /api/v1/history` returns the snapshot plus bounded session history. Both require `Authorization: Bearer <session token>`. All write operations are unsupported. No CORS is enabled.

```sh
curl -H "Authorization: Bearer $ARM_TOKEN" http://127.0.0.1:8765/api/v1/status
```

## Advisory policy

Critical kernel pressure or reported temperature at/above 95°C yields RED; warning pressure, temperature at/above 85°C, or swap increase of at least 256 MiB between consecutive samples yields YELLOW. Missing pressure, temperature or swap yields UNKNOWN unless a higher severity is known. Thresholds are experimental defaults, not hardware safety guarantees. GREEN indicates only that observed conditions have not triggered the configured rules. Temperatures from macmon are CPU/GPU averages, not hottest individual sensors. Swap allocation is not swap throughput. CPU process percentages can exceed 100% on multicore systems. Memory estimates may differ from Activity Monitor. macmon values and sensor availability vary by OS and hardware.

## Validation and roadmap

See [test report](docs/TEST_REPORT.md) and [architecture](docs/ARCHITECTURE.md). Hardware validation on a physical Mac is outstanding. Automatic cooling changes, model-specific workload control, persistent learning, and a remote/mobile interface are future features, not implemented in v0.1.0. All write adapters must be separately reviewed and tested before activation.

## Privacy and licensing

Telemetry stays local. History is session-only. JSON exports omit the process list; review exports before publishing. No proprietary AI Orchestrator code, model weights, credentials or user files are included. MIT license for this independently authored source distribution; optional external software retains its own license. Maintainer approval is required before public release.
