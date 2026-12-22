import pytest
from ai_evals_complete_process import *

def fresh_at(step_target):
    p = EvaluationProcess()
    if step_target >= 2: p.understand_context(ProductContext())
    if step_target >= 3: p.build_dataset(40)
    if step_target >= 4: p.implement_metrics(["accuracy"])
    if step_target >= 5: p.configure_log_filtering(["thumbs-down"])
    if step_target >= 6: p.select_production_metrics(["retry-rate"])
    if step_target >= 7: p.enable_guardrails_and_flywheel(["pii-redaction"])
    return p

def test_steps_have_two_phases():
    assert [s.phase for s in Step] == ["pre-deployment"]*3 + ["production"]*4

def test_context_requires_stakeholders_and_use_cases():
    p = EvaluationProcess()
    with pytest.raises(GateError):
        p.understand_context(ProductContext(stakeholders=(), initial_use_cases=()))

def test_cannot_skip_context():
    with pytest.raises(GateError):
        EvaluationProcess().build_dataset(10)

def test_cannot_skip_dataset():
    p = fresh_at(2)
    with pytest.raises(GateError):
        p.implement_metrics(["accuracy"])

def test_empty_dataset_rejected():
    with pytest.raises(GateError):
        fresh_at(2).build_dataset(0)

def test_deployment_gate_needs_metrics():
    with pytest.raises(GateError):
        fresh_at(3).implement_metrics([])

def test_deployment_after_gate():
    p = fresh_at(4)
    assert p.deployed and p.step is Step.LOG_FILTERING

def test_log_filtering_rules_required():
    with pytest.raises(GateError):
        fresh_at(4).configure_log_filtering([])

def test_production_signals_required():
    with pytest.raises(GateError):
        fresh_at(5).select_production_metrics([])

def test_guardrails_required():
    with pytest.raises(GateError):
        fresh_at(6).enable_guardrails_and_flywheel([])

def test_cannot_close_loop_without_discovery():
    with pytest.raises(GateError):
        fresh_at(7).close_loop()

def test_discovery_expands_dataset_and_scores():
    p = fresh_at(7)
    r = p.discover_issues(issues=10, failures=5)
    assert r.dataset_cases == 50 and r.score == 0.9

def test_negative_counts_rejected():
    with pytest.raises(GateError):
        fresh_at(7).discover_issues(issues=-1, failures=0)

def test_close_loop_starts_next_cycle():
    p = fresh_at(7); p.discover_issues(3, 2); p.close_loop()
    assert p.cycle == 2 and p.step is Step.UNDERSTAND_CONTEXT

def test_second_cycle_needs_fresh_discovery():
    p = fresh_at(7); p.discover_issues(3, 2); p.close_loop()
    p.understand_context(ProductContext()); p.build_dataset(10)
    p.implement_metrics(["accuracy"]); p.configure_log_filtering(["x"])
    p.select_production_metrics(["y"]); p.enable_guardrails_and_flywheel(["z"])
    with pytest.raises(GateError):
        p.close_loop()

def test_flywheel_score_improves():
    h = run_flywheel(3)
    assert h[0].score < h[1].score < h[2].score

def test_flywheel_dataset_grows():
    h = run_flywheel(3)
    assert h[0].dataset_cases < h[1].dataset_cases < h[2].dataset_cases

def test_out_of_order_action_rejected():
    p = fresh_at(4)
    with pytest.raises(GateError):
        p.enable_guardrails_and_flywheel(["pii"])
