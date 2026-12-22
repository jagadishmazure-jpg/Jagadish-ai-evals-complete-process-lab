"""Complete evaluation process as a state machine. Fictional, offline.

Running example: NorthHarvest Retail Group support assistant.
Phase 1 (pre-deployment) builds confidence; phase 2 (production) keeps
checks and balances live and notifies the team when the product is wrong.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum

class Step(Enum):
    UNDERSTAND_CONTEXT = 1
    BUILD_DATASETS = 2
    IMPLEMENT_METRICS = 3
    LOG_FILTERING = 4
    METRIC_SELECTION = 5
    GUARDRAILS_FLYWHEELS = 6
    ISSUE_DISCOVERY = 7

    @property
    def phase(self) -> str:
        return "pre-deployment" if self.value <= 3 else "production"

class GateError(Exception):
    """Raised when a phase gate or transition rule is violated."""

@dataclass
class ProductContext:
    name: str = "NorthHarvest support assistant"
    stakeholders: tuple = ("support leads", "customers", "compliance")
    customer_types: tuple = ("retail shoppers", "enterprise accounts")
    initial_use_cases: tuple = ("order status", "refund eligibility")

@dataclass
class CycleReport:
    cycle: int
    dataset_cases: int
    failures: int
    score: float
    issues_discovered: int

class EvaluationProcess:
    """Seven steps in order, with gates that cannot be skipped.

    Gates:
    - No deployment (step 4) without context, a reference dataset, and metrics.
    - No loop closure (back to step 1) without issue discovery.
    """
    def __init__(self, context: ProductContext | None = None):
        self.context = context
        self.step = Step.UNDERSTAND_CONTEXT
        self.dataset_cases = 0
        self.metrics: list[str] = []
        self.production_signals: list[str] = []
        self.guardrails: list[str] = []
        self.issues_discovered = 0
        self.deployed = False
        self.cycle = 1
        self._failures = 0
        self.history: list[CycleReport] = []

    # --- step actions -----------------------------------------------------
    def understand_context(self, context: ProductContext) -> None:
        self._require(Step.UNDERSTAND_CONTEXT)
        if not context.stakeholders or not context.initial_use_cases:
            raise GateError("context needs stakeholders and limited initial use cases")
        self.context = context
        self.step = Step.BUILD_DATASETS

    def build_dataset(self, cases: int) -> None:
        self._require(Step.BUILD_DATASETS)
        if cases <= 0:
            raise GateError("reference dataset must contain cases")
        self.dataset_cases += cases
        self.step = Step.IMPLEMENT_METRICS

    def implement_metrics(self, metrics: list[str]) -> None:
        self._require(Step.IMPLEMENT_METRICS)
        if not metrics:
            raise GateError("at least one offline metric is required")
        self.metrics = list(metrics)
        # Deployment gate is checked on entering production (step 4).
        self._check_deployment_gate()
        self.deployed = True
        self.step = Step.LOG_FILTERING

    def configure_log_filtering(self, rules: list[str]) -> None:
        self._require(Step.LOG_FILTERING)
        if not rules:
            raise GateError("log filtering rules are required in production")
        self.step = Step.METRIC_SELECTION

    def select_production_metrics(self, signals: list[str]) -> None:
        self._require(Step.METRIC_SELECTION)
        if not signals:
            raise GateError("production needs user/conversation/usability signals")
        self.production_signals = list(signals)
        self.step = Step.GUARDRAILS_FLYWHEELS

    def enable_guardrails_and_flywheel(self, guardrails: list[str]) -> None:
        self._require(Step.GUARDRAILS_FLYWHEELS)
        if not guardrails:
            raise GateError("online guardrails are required")
        self.guardrails = list(guardrails)
        self.step = Step.ISSUE_DISCOVERY

    def discover_issues(self, issues: int, failures: int) -> CycleReport:
        self._require(Step.ISSUE_DISCOVERY)
        if issues < 0 or failures < 0:
            raise GateError("issue and failure counts cannot be negative")
        self.issues_discovered += issues
        self._failures = failures
        # Flywheel: discovered issues become permanent dataset cases.
        self.dataset_cases += issues
        report = CycleReport(self.cycle, self.dataset_cases, failures,
                             self.score(), issues)
        self.history.append(report)
        return report

    def close_loop(self) -> None:
        """Return to step 1 for the next cycle. Requires issue discovery."""
        self._require(Step.ISSUE_DISCOVERY)
        if not self.history or self.history[-1].cycle != self.cycle:
            raise GateError("cannot close the loop without issue discovery")
        self.cycle += 1
        self.step = Step.UNDERSTAND_CONTEXT

    # --- gates and scoring --------------------------------------------------
    def _require(self, step: Step) -> None:
        if self.step is not step:
            raise GateError(f"expected step {step.name}, currently at {self.step.name}")

    def _check_deployment_gate(self) -> None:
        if self.context is None:
            raise GateError("cannot deploy without understood context")
        if self.dataset_cases <= 0:
            raise GateError("cannot deploy without a reference dataset")
        if not self.metrics:
            raise GateError("cannot deploy without implemented metrics")

    def score(self) -> float:
        """Measured pass rate over the reference dataset for this cycle."""
        if self.dataset_cases == 0:
            return 0.0
        return round(max(0.0, 1.0 - self._failures / self.dataset_cases), 4)

def run_flywheel(cycles: int = 3) -> list[CycleReport]:
    """Deterministic flywheel: each cycle finds issues, grows the dataset,
    fixes causes, and the measured score improves."""
    proc = EvaluationProcess()
    failures_by_cycle = [18, 9, 4, 2, 1]
    issues_by_cycle = [12, 8, 5, 3, 2]
    for i in range(cycles):
        proc.understand_context(ProductContext())
        proc.build_dataset(40 if i == 0 else 0 + 10)
        proc.implement_metrics(["refund-eligibility-accuracy", "tone-scale"])
        proc.configure_log_filtering(["enterprise-priority", "thumbs-down", "abandonment"])
        proc.select_production_metrics(["repeat-question-rate", "edit-ratio", "retry-rate"])
        proc.enable_guardrails_and_flywheel(["pii-redaction", "uncertainty-escalation"])
        proc.discover_issues(issues_by_cycle[i], failures_by_cycle[i])
        if i < cycles - 1:
            proc.close_loop()
    return proc.history
