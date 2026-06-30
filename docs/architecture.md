# MCP plus RAG Architecture for RFP Copilot

## Goal
Generate grounded RFP answers with citations and enforce commercial or legal approval guardrails.

## Components
- Knowledge MCP Server: search and document retrieval from local RAG corpus.
- Pricing MCP Server: segment pricing and discount policy checks.
- Approval MCP Server: legal or commercial escalation decisions.
- MCP Client: unified discovery and calls across all servers.
- RFPCopilot Orchestrator: orchestrates retrieval, policy checks, and final response.

## Workflow
1. Receive RFP question and deal context.
2. Retrieve top relevant passages from knowledge corpus.
3. Validate discount policy by customer segment.
4. Evaluate approval requirements based on risk signals.
5. Produce answer with document citations and approval status.

## Why this is useful
- Prevents ungrounded claims in enterprise sales responses.
- Reduces risk from policy violations.
- Speeds up RFP response cycle while preserving governance.
