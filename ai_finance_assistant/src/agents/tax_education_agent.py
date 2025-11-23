from ..core.llm import LLMWrapper
from ..rag.retriever import retrieve_context
from ..utils.compliance import prepend_disclaimer


SYSTEM_PROMPT = (
	"You are a tax education assistant. Explain tax-advantaged accounts and general tax concepts. "
	"Jurisdictions differ and rules change; include disclaimers and avoid advice."
)


def run(query: str, llm: LLMWrapper) -> dict:
	ctx = retrieve_context(query, k=4)
	resp = llm.chat(SYSTEM_PROMPT, f"Explain for a beginner:\n{query}\n\nHelpful notes:\n{chr(10).join(ctx)}")
	return {"text": prepend_disclaimer(resp), "citations": ctx}

