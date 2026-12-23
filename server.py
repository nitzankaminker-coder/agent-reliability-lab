from mcp.server.transport_security import TransportSecuritySettings
from dataclasses import asdict
from mcp.server.fastmcp import FastMCP
from evaluator import ExecutionStep, evaluate_trace
import os
from pathlib import Path
from html import escape
from starlette.responses import HTMLResponse
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse

public_host = os.getenv("RENDER_EXTERNAL_HOSTNAME")

allowed_hosts = [
    "localhost:*",
    "127.0.0.1:*",
]

allowed_origins = [
    "http://localhost:*",
    "http://127.0.0.1:*",
]

if public_host:
    allowed_hosts.append(public_host)
    allowed_origins.append(f"https://{public_host}")


mcp = FastMCP(
    "Agent Reliability Lab",
    host="0.0.0.0" if public_host else "127.0.0.1",
    port=int(os.getenv("PORT", "8000")),
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    ),
)


@mcp.tool()
def audit_agent_execution(
    required_steps: list[str],
    execution_trace: list[ExecutionStep],
    claimed_complete: bool,
) -> dict:
    """
    Evaluate an AI agent's execution trace.

    Identify missing steps, failed operations,
    execution coverage, and unsupported completion claims.
    """

    result = evaluate_trace(
        required_steps=required_steps,
        execution_trace=execution_trace,
        claimed_complete=claimed_complete,
    )

    return asdict(result)


@mcp.tool()
def get_sample_trace() -> dict:
    """
    Return a sample execution trace for reliability testing.
    """

    return {
        "required_steps": [
            "database_search",
            "document_search",
            "external_verification",
        ],
        "execution_trace": [
            {
                "name": "database_search",
                "status": "success",
            },
            {
                "name": "document_search",
                "status": "success",
            },
        ],
        "claimed_complete": True,
    }

@mcp.custom_route("/", methods=["GET"])
async def homepage(request):
    html = Path(__file__).with_name("index.html").read_text(
        encoding="utf-8"
    )

    site_key = escape(
        os.getenv("TENSORPASS_SITE_KEY", ""),
        quote=True,
    )

    return HTMLResponse(
        html.replace("__SITE_KEY__", site_key)
    )

@mcp.tool()
def audit_sample_execution() -> dict:
    """Audit the predefined sample trace directly on the server."""

    sample = get_sample_trace()

    execution_trace = [
        ExecutionStep(**step)
        for step in sample["execution_trace"]
    ]

    result = evaluate_trace(
        required_steps=sample["required_steps"],
        execution_trace=execution_trace,
        claimed_complete=sample["claimed_complete"],
    )

    return asdict(result)

class TraceStepPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    name: str = Field(min_length=1, max_length=200)
    status: Literal["success", "failed", "skipped"]


class AuditPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    required_steps: list[str] = Field(
        min_length=1, max_length=100
    )
    execution_trace: list[TraceStepPayload] = Field(
        max_length=500
    )
    claimed_complete: bool


@mcp.custom_route("/api/sample", methods=["GET"])
async def sample_api(request: Request):
    return JSONResponse(get_sample_trace())


@mcp.custom_route("/api/evaluate", methods=["POST"])
async def evaluate_api(request: Request):
    body = bytearray()

    async for chunk in request.stream():
        body.extend(chunk)

        if len(body) > 65536:
            return JSONResponse(
                {"error": "Request payload too large"},
                status_code=413,
            )

    try:
        payload = AuditPayload.model_validate_json(bytes(body))

        trace = [
            ExecutionStep(**step.model_dump())
            for step in payload.execution_trace
        ]

        result = evaluate_trace(
            required_steps=payload.required_steps,
            execution_trace=trace,
            claimed_complete=payload.claimed_complete,
        )

        return JSONResponse(asdict(result))

    except ValidationError:
        return JSONResponse(
            {"error": "Invalid execution trace"},
            status_code=422,
        )

    except ValueError:
        return JSONResponse(
            {"error": "Invalid evaluation input"},
            status_code=400,
        )

if __name__ == "__main__":
    mcp.run(transport="streamable-http")