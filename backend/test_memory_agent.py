import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Stub chromadb so the unit test runs without heavy vector-db dependencies.
chromadb_mod = types.ModuleType("chromadb")
chromadb_mod.PersistentClient = lambda path: None
utils_mod = types.ModuleType("chromadb.utils")
ef_mod = types.ModuleType("chromadb.utils.embedding_functions")
ef_mod.SentenceTransformerEmbeddingFunction = lambda model_name: None
sys.modules.setdefault("chromadb", chromadb_mod)
sys.modules.setdefault("chromadb.utils", utils_mod)
sys.modules.setdefault("chromadb.utils.embedding_functions", ef_mod)

from agents import memory_agent  # noqa: E402


def test_memory_retrieve_rejects_whitespace_query() -> None:
    res = memory_agent.memory_retrieve({"query": "   \t\n  "})
    assert res == {"past_memories": [], "current_agent": "memory_retrieve"}


def test_memory_retrieve_clamps_n_results_and_handles_none_metadatas() -> None:
    seen_n_results: list[int] = []

    class FakeCollection:
        def count(self) -> int:
            return 1

        def query(self, query_texts, n_results: int):
            seen_n_results.append(n_results)
            return {"documents": [["doc-1"]], "metadatas": [None]}

    class FakeClient:
        def get_or_create_collection(self, name: str, embedding_function):
            return FakeCollection()

    orig_client = memory_agent.get_chroma_client
    orig_emb = memory_agent.get_embedding_function
    try:
        memory_agent.get_chroma_client = lambda: FakeClient()
        memory_agent.get_embedding_function = lambda: None
        res = memory_agent.memory_retrieve({"query": "test query"})
    finally:
        memory_agent.get_chroma_client = orig_client
        memory_agent.get_embedding_function = orig_emb

    assert seen_n_results == [1]
    assert len(res["past_memories"]) == 1
    assert "Unknown Query" in res["past_memories"][0]
    assert "doc-1" in res["past_memories"][0]
