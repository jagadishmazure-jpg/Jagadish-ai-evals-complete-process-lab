import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from ai_evals_complete_process import *

print("NorthHarvest support assistant — seven steps, two phases")
for s in Step:
    print(f"  step {s.value}: {s.name.lower().replace('_',' ')} [{s.phase}]")

print("flywheel cycles (issues become dataset cases; score improves):")
for r in run_flywheel(3):
    print(f"  cycle {r.cycle}: dataset={r.dataset_cases} failures={r.failures} "
          f"score={r.score:.3f} issues_discovered={r.issues_discovered}")

proc = EvaluationProcess()
try:
    proc.build_dataset(10)
except GateError as e:
    print(f"gate correctly rejected skipping context: {e}")
