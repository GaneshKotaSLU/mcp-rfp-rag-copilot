#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import json

from rich.console import Console
from rich.panel import Panel

from rfp_rag_copilot.agent.orchestrator import RFPCopilot
from rfp_rag_copilot.models import RFPRequest


async def run(question: str, customer: str, segment: str, discount: float) -> None:
    console = Console()
    copilot = RFPCopilot()

    try:
        tools = await copilot.initialize()
        console.print(Panel(f"Connected MCP tools: {len(tools)}", title="Startup", style="cyan"))

        req = RFPRequest(
            question=question,
            customer_name=customer,
            customer_segment=segment,
            requested_discount_pct=discount,
        )
        result = await copilot.answer_rfp(req)

        console.print(Panel(result["response"]["answer"], title="RFP Answer", style="green"))
        console.print(
            Panel(
                json.dumps(result["evaluation"], indent=2),
                title="Evaluation",
                style="yellow",
            )
        )
        if result.get("approval_ticket"):
            console.print(
                Panel(
                    json.dumps(result["approval_ticket"], indent=2),
                    title="Approval Ticket",
                    style="red",
                )
            )
    finally:
        await copilot.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RFP RAG MCP demo")
    parser.add_argument(
        "--question",
        default="Do you support GDPR data residency and what discount can you offer at 30 percent?",
    )
    parser.add_argument("--customer", default="Acme Holdings")
    parser.add_argument(
        "--segment",
        default="ENTERPRISE",
        choices=["SMB", "MID_MARKET", "ENTERPRISE"],
    )
    parser.add_argument("--discount", type=float, default=30.0)
    args = parser.parse_args()

    asyncio.run(run(args.question, args.customer, args.segment, args.discount))


if __name__ == "__main__":
    main()
