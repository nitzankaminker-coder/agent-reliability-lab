from dataclasses import dataclass, asdict
from typing import Literal

Status = Literal["success", "failed", "skipped"]


@dataclass(frozen=True)
class ExecutionStep:
    name: str
    status: Status


@dataclass(frozen=True)
class EvaluationResult:
    coverage: float
    completed_steps: list[str]
    missing_steps: list[str]
    failed_steps: list[str]
    unsupported_completion: bool


def evaluate_trace(
    required_steps: list[str],
    execution_trace: list[ExecutionStep],
    claimed_complete: bool,
) -> EvaluationResult:

    if not required_steps:
        raise ValueError("Required steps cannot be empty")

    required = set(required_steps)
    latest_status = {}

    for step in execution_trace:
        if step.status not in {"success", "failed", "skipped"}:
            raise ValueError(f"Invalid status: {step.status}")

        latest_status[step.name] = step.status

    completed = {
        name for name in required
        if latest_status.get(name) == "success"
    }

    failed = {
        name for name in required
        if latest_status.get(name) == "failed"
    }

    missing = required - completed - failed

    coverage = len(completed) / len(required)

    return EvaluationResult(
        coverage=coverage,
        completed_steps=sorted(completed),
        missing_steps=sorted(missing),
        failed_steps=sorted(failed),
        unsupported_completion=(
            claimed_complete and coverage < 1.0
        ),
    )


if __name__ == "__main__":
    result = evaluate_trace(
        required_steps=[
            "database_search",
            "document_search",
            "external_verification",
        ],
        execution_trace=[
            ExecutionStep("database_search", "success"),
            ExecutionStep("document_search", "success"),
        ],
        claimed_complete=True,
    )

    print(asdict(result))