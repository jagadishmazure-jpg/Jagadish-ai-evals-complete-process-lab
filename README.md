# AI Evals — Complete Evaluation Process Lab

By Aventure Cloud

A working, offline model of the complete evaluation process as a state
machine: seven steps across two phases (pre-deployment and production), with
phase gates that reject shortcuts, and a flywheel where discovered issues
become permanent dataset cases and the measured score improves cycle by cycle.

**For recruiters:** this lab shows end-to-end AI evaluation process design —
context first, reference datasets, offline metrics, then production log
filtering, signal selection, guardrails, and issue discovery feeding back
into the next cycle. Fictional company (NorthHarvest Retail Group), fictional
data, standard library only, no network, no live model.

## Architecture

```mermaid
flowchart LR
  A[1 Context] --> B[2 Datasets] --> C[3 Metrics]
  C -->|deployment gate| D[4 Log filtering]
  D --> E[5 Metric selection] --> F[6 Guardrails + flywheel]
  F --> G[7 Issue discovery]
  G -->|loop gate| A
```

## How it works

- `EvaluationProcess` enforces step order; out-of-order actions raise
  `GateError` instead of being quietly allowed.
- Deployment gate: production (step 4) is unreachable without understood
  context, a non-empty reference dataset, and implemented metrics.
- Loop gate: a cycle cannot close, and the next cannot start, until issue
  discovery has run for the current cycle.
- `run_flywheel()` runs deterministic cycles: issues found become dataset
  cases, causes are fixed, failures fall, and the measured score rises.

## Real run output

```text
NorthHarvest support assistant — seven steps, two phases
  step 1: understand context [pre-deployment]
  step 2: build datasets [pre-deployment]
  step 3: implement metrics [pre-deployment]
  step 4: log filtering [production]
  step 5: metric selection [production]
  step 6: guardrails flywheels [production]
  step 7: issue discovery [production]
flywheel cycles (issues become dataset cases; score improves):
  cycle 1: dataset=52 failures=18 score=0.654 issues_discovered=12
  cycle 2: dataset=70 failures=9 score=0.871 issues_discovered=8
  cycle 3: dataset=85 failures=4 score=0.953 issues_discovered=5
gate correctly rejected skipping context: expected step BUILD_DATASETS, currently at UNDERSTAND_CONTEXT
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with pytest available; PYTHONPATH is set in pyproject
```

## Honest limits

The scores are a deterministic illustration of the flywheel, not measurements
of a real product. Real cycles need human judgement about which issues matter
and which metrics to trust — the process supports that thinking, it does not
replace it. Nothing here calls a live model or touches real customer data.
