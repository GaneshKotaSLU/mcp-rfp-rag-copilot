from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from rfp_rag_copilot.rag.retriever import LocalRetriever

mcp = FastMCP("knowledge-server", instructions="Retrieves grounded passages from knowledge docs.")
retriever = LocalRetriever()


@mcp.tool()
def search_knowledge(query: str, top_k: int = 3) -> str:
    """Search knowledge base and return top matching passages."""
    return json.dumps({"query": query, "results": retriever.search(query, top_k=top_k)}, indent=2)


@mcp.tool()
def get_document(doc_id: str) -> str:
    """Return full document by id."""
    return json.dumps(retriever.get_doc(doc_id), indent=2)


if __name__ == "__main__":
    mcp.run()
