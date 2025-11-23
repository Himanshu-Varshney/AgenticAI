import os
from typing import List, Optional

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

from .logging import get_logger


logger = get_logger(__name__)


class LLMWrapper:
	def __init__(
		self,
		model_provider: str = "openai",
		model_name: str = "gpt-4o-mini",
		embedding_model: str = "text-embedding-3-small",
	) -> None:
		self.model_provider = model_provider
		self.model_name = model_name
		self.embedding_model = embedding_model
		self._chat = None
		self._emb = None
		self._init_models()

	def _init_models(self) -> None:
		provider = (self.model_provider or "auto").lower()
		if provider in ("openai", "auto"):
			key = os.getenv("OPENAI_API_KEY")
			if key:
				self._chat = ChatOpenAI(model=self.model_name, temperature=0.2)
				self._emb = OpenAIEmbeddings(model=self.embedding_model)
				logger.info("LLM configured: OpenAI")
				return
		# Fallbacks
		self._chat = None
		try:
			self._emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
			logger.info("Embeddings configured: HuggingFace (local)")
		except Exception as e:
			logger.warning("Failed to init local embeddings: %s", e)
			self._emb = None
		logger.warning("LLM not configured (no API key). Using stub responses.")

	def embedder(self):
		return self._emb

	def chat(self, system_prompt: str, user_prompt: str) -> str:
		if self._chat is None:
			# Very simple stub for offline runs
			return f"(Stubbed LLM) {user_prompt[:500]}"
		messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
		resp = self._chat.invoke(messages)
		return resp.content if hasattr(resp, "content") else str(resp)

	def summarize(self, texts: List[str], instruction: Optional[str] = None) -> str:
		if not texts:
			return ""
		joined = "\n\n".join(texts[:8])
		prompt = f"Summarize:\n{joined}"
		if instruction:
			prompt = f"{instruction}\n\n{prompt}"
		return self.chat("You are a concise financial educator.", prompt)


