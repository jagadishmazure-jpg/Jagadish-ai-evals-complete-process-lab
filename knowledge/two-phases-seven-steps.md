# Two phases, seven steps

By Aventure Cloud

Phase 1, pre-deployment, builds confidence: understand context, build
reference datasets, implement offline metrics. Phase 2, production, keeps
checks and balances live: log filtering, production metric selection,
guardrails and flywheels, issue discovery. Step 7 feeds back to step 1.

```mermaid
flowchart LR
  A[1 Context] --> B[2 Datasets] --> C[3 Metrics] --> D[4 Log filtering]
  D --> E[5 Metric selection] --> F[6 Guardrails + flywheel] --> G[7 Issue discovery]
  G --> A
```
