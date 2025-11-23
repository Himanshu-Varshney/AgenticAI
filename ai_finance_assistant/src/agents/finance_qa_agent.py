from typing import Dict

from ..core.llm import LLMWrapper
from ..rag.retriever import retrieve_context
from ..utils.compliance import prepend_disclaimer


SYSTEM_PROMPT = (
	"You are a helpful financial education assistant. Explain concepts simply, "
	"define terms, and provide neutral, educational context. Do not give personalized advice."
)


def run(query: str, llm: LLMWrapper) -> Dict:
	ctx_docs = retrieve_context(query, k=4)
	citations = "\n\nSources:\n" + "\n".join(f"- {c[:120]}..." for c in ctx_docs) if ctx_docs else ""
	resp = llm.chat(SYSTEM_PROMPT, f"Question: {query}\n\nUse these notes if helpful:\n{chr(10).join(ctx_docs[:6])}")
	return {"text": prepend_disclaimer(resp + citations), "citations": ctx_docs}


