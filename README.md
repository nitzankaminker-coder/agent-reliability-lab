# Agent Reliability Lab

Evidence-based reliability evaluation for AI agent execution,
with deterministic assessment, MCP tool integration,
and an interactive evaluation dashboard.

## Live Demo

https://agent-reliability-lab-yn76.onrender.com

The free hosting instance may require a cold start.

## Problem Statement

AI agents can report successful task completion even when
required operations have failed, been skipped, or never executed.

Agent Reliability Lab evaluates completion claims against
structured execution evidence rather than relying solely
on the language model's assessment.

## Features

- Deterministic execution coverage evaluation
- Detection of missing and failed operations
- Retry-aware evaluation using the latest recorded status
- Detection of unsupported completion claims
- Interactive dashboard with editable JSON execution traces
- Five predefined evaluation scenarios
- MCP tools integrated with TensorPass AI Connect
- REST API with input validation and payload size limits
- Automated unit and API integration tests

## Architecture

```mermaid
flowchart TD
    U[User] --> D[Interactive Dashboard]
    U --> A[TensorPass AI Connect]
    D --> R[REST API]
    A --> M[MCP Server]
    R --> E[Python Evaluation Engine]
    M --> E
    E --> O[Structured Evaluation Result]
    O --> D
    O --> A
```

The evaluation engine is independent of the language model.
The dashboard receives evaluation results directly from
the Python backend, while the AI assistant can explain
results through MCP tools.

## Evaluation Metrics

| Metric | Definition |
| --- | --- |
| Execution Coverage | Successful required steps divided by unique required steps |
| Completed Steps | Required operations with a successful latest status |
| Missing Steps | Required operations absent from the trace or marked skipped |
| Failed Steps | Required operations with a failed latest status |
| Unsupported Completion | A completion claim made while coverage is below 100% |

## Engineering Case Study

During end-to-end integration testing, the language model
retrieved a predefined execution trace but supplied different
execution evidence to the evaluation tool.

The original sample contained three required operations,
two successful operations, and one missing operation.

The assistant initially reported 40% coverage instead of
the expected 66.67%.

Direct MCP testing confirmed that the server returned
the correct sample data.

### Resolution

A deterministic MCP tool, `audit_sample_execution`,
was introduced to retrieve and evaluate the sample
within the Python backend.

This removed the need for the language model to reconstruct
sample execution evidence between tool calls.

| Metric | Before | After |
| --- | --- | --- |
| Reported Coverage | 40% | 66.67% |
| Missing Steps | 2 | 1 |
| Failed Steps | 1 | 0 |
| Evidence Consistency | Incorrect | Correct for the tested sample |

Regression tests were added to verify sample evaluation
and evidence consistency.

These results describe an observed integration failure
and its resolution for the tested scenario,
not a general guarantee of LLM reliability.

## MCP Tools

- `get_sample_trace`
- `audit_agent_execution`
- `audit_sample_execution`

## REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/sample` | Retrieve a predefined execution trace |
| POST | `/api/evaluate` | Evaluate a structured execution trace |

## Local Installation

```bash
git clone https://github.com/nitzankaminker-coder/agent-reliability-lab.git
cd agent-reliability-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:8000 in your browser.

The evaluation dashboard works independently of the
AI assistant. TensorPass-specific access requires the
appropriate site configuration.

## Testing

```bash
python -m unittest -v
```

Current test suite:

- 5 core evaluator tests
- 2 deterministic sample audit tests
- 3 API integration and validation tests
- 5 evaluation scenarios covered by API subtests

## Technology Stack

- Python
- FastMCP
- Pydantic
- Starlette
- Uvicorn
- HTML, CSS and JavaScript
- TensorPass AI Connect
- Git and GitHub
- Render

## Limitations

- Evaluation depends on the accuracy of the supplied trace.
- External actions and factual claims are not independently verified.
- Completion claims are provided explicitly rather than
  inferred from unstructured agent responses.
- Retry handling uses the latest recorded status of each step.
- The LLM may still misrepresent tool results in its explanation.

## Future Improvements

- Execution trace adapters for agent frameworks
- Batch evaluation and benchmark datasets
- Latency and tool usage metrics
- Automated comparison of agent-reported and
  evidence-based outcomes

## Author

Nitzan Kaminker

AI Systems | Python | LLM Agents | AI Evaluation