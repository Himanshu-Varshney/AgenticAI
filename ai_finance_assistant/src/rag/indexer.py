import os
import glob
from typing import List

import yaml
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

from ..core.llm import LLMWrapper
from ..core.logging import get_logger


logger = get_logger(__name__)


def load_config() -> dict:
	cfg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config.yaml")
	with open(cfg_path, "r", encoding="utf-8") as f:
		return yaml.safe_load(f)


def _load_documents(articles_dir: str) -> List:
	paths = sorted(glob.glob(os.path.join(articles_dir, "*.md")) + glob.glob(os.path.join(articles_dir, "*.txt")))
	docs = []
	for p in paths:
		try:
			docs.extend(TextLoader(p, encoding="utf-8").load())
		except Exception as e:
			logger.warning("Failed to load %s: %s", p, e)
	return docs


def build_or_load_vectorstore() -> Chroma:
	cfg = load_config()
	articles_dir = cfg["app"]["articles_dir"]
	persist_dir = cfg["app"]["persist_dir"]
	os.makedirs(persist_dir, exist_ok=True)
	os.makedirs(articles_dir, exist_ok=True)

	llm = LLMWrapper(
		model_provider=cfg["app"]["model_provider"],
		model_name=cfg["app"]["model_name"],
		embedding_model=cfg["app"]["embedding_model"],
	)
	embedder = llm.embedder()
	if embedder is None:
		logger.warning("No embedding model available. Skipping index build; RAG will be disabled.")
		return None

	# Build or load Chroma
	existing = os.listdir(persist_dir)
	if existing:
		logger.info("Loading existing ChromaDB from %s", persist_dir)
		return Chroma(collection_name="finance_kb", persist_directory=persist_dir, embedding_function=embedder)

	logger.info("Indexing documents from %s", articles_dir)
	docs = _load_documents(articles_dir)
	if not docs:
		logger.warning("No documents found to index.")
	text_splitter = RecursiveCharacterTextSplitter(
		chunk_size=cfg["rag"]["chunk_size"],
		chunk_overlap=cfg["rag"]["chunk_overlap"],
	)
	chunks = text_splitter.split_documents(docs)

	vs = Chroma.from_documents(
		documents=chunks,
		embedding=embedder,
		collection_name="finance_kb",
		persist_directory=persist_dir,
	)
	logger.info("Chroma index built with %d chunks", len(chunks))
	return vs


if __name__ == "__main__":
	_ = build_or_load_vectorstore()
	logger.info("Index step finished (may be empty if embeddings unavailable).")


