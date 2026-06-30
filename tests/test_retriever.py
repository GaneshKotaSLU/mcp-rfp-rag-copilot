from rfp_rag_copilot.rag.retriever import LocalRetriever


def test_retriever_returns_results() -> None:
    retriever = LocalRetriever()
    results = retriever.search("gdpr encryption controls", top_k=2)
    assert len(results) >= 1
    assert results[0]["score"] > 0
