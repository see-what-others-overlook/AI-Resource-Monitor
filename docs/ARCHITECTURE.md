# Architecture

```mermaid
flowchart TD
  A[macOS sysctl / vm_stat / top / ps] --> C[Read-only collector]
  B[Optional macmon CLI] --> C
  C --> D[Validated nullable metrics]
  D --> E[Advisory policy]
  E --> F[240 sample session history]
  F --> G[Loopback dashboard]
  F --> H[Read-only token API]
  H -. Future integration .-> I[Private orchestrator]
```

Native commands have timeouts and are executed without a shell or sudo. The collector requests a single optional macmon sample in parallel with native commands. Unknown metrics remain null. Native swap values support both decimal separators. Native memory is an estimate based on anonymous pages, purgeable pages, wired pages and compressor occupancy. macmon telemetry takes precedence when valid. Process RSS is not unified GPU memory.

Sampling runs in one worker independent of browser clients. Interval is a delay after each completed sample; it is not a fixed wall-clock guarantee. A bounded history is kept in memory only. API and browser bind to loopback; a random per-session token and Host check mitigate some cross-origin access. Local clients are trusted; this is not multi-user authorization. No remote access is provided. No hardware writes or process signals are sent. Advisory output is not enforcement.

Future work: verify native sensor values on physical M-series systems, implement versioned model adapters and opt-in workload gating, design independent fan-control ownership and fail-safe restoration, and validate on real workloads before making protection claims.
