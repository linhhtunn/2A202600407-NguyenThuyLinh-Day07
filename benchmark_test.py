#!/usr/bin/env python3
"""Generate benchmark queries from sample data."""

from pathlib import Path
from src import (
    Document, EmbeddingStore, KnowledgeBaseAgent,
    _mock_embed, RecursiveChunker
)

# Load sample documents
data_dir = Path("data")
documents = []

# Read python_intro.txt
doc1_path = data_dir / "python_intro.txt"
if doc1_path.exists():
    with open(doc1_path) as f:
        content = f.read()
    doc1 = Document(
        id="python_intro",
        content=content[:2000],  # First 2000 chars
        metadata={"source": "python_intro.txt", "category": "tutorial"}
    )
    documents.append(doc1)

# Read customer_support_playbook.txt
doc2_path = data_dir / "customer_support_playbook.txt"
if doc2_path.exists():
    with open(doc2_path) as f:
        content = f.read()
    doc2 = Document(
        id="customer_support",
        content=content[:2000],
        metadata={"source": "customer_support.txt", "category": "support"}
    )
    documents.append(doc2)

# Create embeddings store
store = EmbeddingStore("benchmark", embedding_fn=_mock_embed)
store.add_documents(documents)

print(f"Loaded {len(documents)} documents")
print(f"Store size: {store.get_collection_size()}")
print()

# Define 5 benchmark queries
queries = [
    ("What is Python and why is it popular?", "Python is a versatile programming language known for readability and ease of use"),
    ("How do I handle customer complaints?", "Listen actively, apologize sincerely, provide solution quickly"),
    ("What are the basic data types in Python?", "int, float, string, list, dict, tuple, set"),
    ("What should I do if a customer is angry?", "Stay calm, acknowledge their frustration, take ownership"),
    ("How can I improve my programming skills?", "Practice regularly, read other code, build projects"),
]

print("Running 5 benchmark queries:\n")
for i, (query, gold_answer) in enumerate(queries, 1):
    print(f"Query {i}: {query}")
    results = store.search(query, top_k=3)
    
    print(f"  Gold Answer: {gold_answer}")
    print(f"  Top-3 Retrieved Chunks:")
    for j, result in enumerate(results, 1):
        content_preview = result['content'][:100] + "..." if len(result['content']) > 100 else result['content']
        print(f"    {j}. Score: {result['score']:.4f}, Content: {content_preview}")
    print()

# Test KnowledgeBaseAgent
print("\n=== Testing KnowledgeBaseAgent ===")
agent = KnowledgeBaseAgent(
    store=store,
    llm_fn=lambda prompt: "Sample LLM answer based on retrieved context."
)

answer = agent.answer("What is Python used for?")
print(f"Agent answer: {answer}")
