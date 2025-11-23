import os
import yaml
from typing import List
from langchain_community.vectorstores import Chroma

from ..core.llm import LLMWrapper
from ..core.logging import get_logger


logger = get_logger(__name__)


def load_config() -> dict:
	cfg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config.yaml")
	with open(cfg_path, "r", encoding="utf-8") as f:
		return yaml.safe_load(f)


def get_retriever() -> Chroma:
	cfg = load_config()
	llm = LLMWrapper(
		model_provider=cfg["app"]["model_provider"],
		model_name=cfg["app"]["model_name"],
		embedding_model=cfg["app"]["embedding_model"],
	)
	embedder = llm.embedder()
	if embedder is None:
		return None
	persist_dir = cfg["app"]["persist_dir"]
	return Chroma(collection_name="finance_kb", persist_directory=persist_dir, embedding_function=embedder)


def retrieve_context(query: str, k: int = 4) -> List[str]:
	cfg = load_config()
	k = cfg["rag"].get("k", k)
	vstore = get_retriever()
	if vstore is None:
		return []
	retriever = vstore.as_retriever(search_kwargs={"k": k})
	docs = retriever.get_relevant_documents(query)
	return [d.page_content for d in docs]


