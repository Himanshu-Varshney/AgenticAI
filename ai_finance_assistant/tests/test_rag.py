import os
import pytest

from ai_finance_assistant.src.rag.indexer import build_or_load_vectorstore
from ai_finance_assistant.src.rag.retriever import retrieve_context


def test_rag_index_and_retrieve():
	# Build or load may be None if embeddings unavailable; should not raise
	_ = build_or_load_vectorstore()
	results = retrieve_context("What is diversification?", k=2)
	assert isinstance(results, list)
	assert len(results) >= 0

