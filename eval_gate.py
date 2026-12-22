import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from ai_evals_complete_process import *

checks = []
def check(name, ok):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}: {name}")

def rejected(fn):
    try:
        fn(); return False
    except GateError:
        return True

p = EvaluationProcess()
check("cannot build dataset before context (bypass rejected)", rejected(lambda: p.build_dataset(10)))
check("cannot deploy metrics before dataset (bypass rejected)",
      rejected(lambda: p.implement_metrics(["accuracy"])))
p.understand_context(ProductContext())
check("empty dataset rejected", rejected(lambda: p.build_dataset(0)))
p.build_dataset(40)
check("no metrics rejected at deployment gate", rejected(lambda: p.implement_metrics([])))
p.implement_metrics(["refund-accuracy"])
check("deployed only after context+dataset+metrics", p.deployed and p.step is Step.LOG_FILTERING)
p.configure_log_filtering(["thumbs-down"])
p.select_production_metrics(["retry-rate"])
p.enable_guardrails_and_flywheel(["pii-redaction"])
check("cannot close loop without issue discovery (bypass rejected)", rejected(p.close_loop))
report = p.discover_issues(issues=6, failures=5)
check("discovered issues expand the dataset", report.dataset_cases == 46)
p.close_loop()
check("loop returns to step 1 for cycle 2", p.step is Step.UNDERSTAND_CONTEXT and p.cycle == 2)

history = run_flywheel(3)
check("flywheel score improves across cycles",
      history[0].score < history[1].score < history[2].score)
check("flywheel dataset grows across cycles",
      history[0].dataset_cases < history[1].dataset_cases < history[2].dataset_cases)

print("GATE:", "PASS" if all(checks) else "FAIL")
sys.exit(0 if all(checks) else 1)
