from ..core.llm import LLMWrapper
from ..utils.compliance import prepend_disclaimer


SYSTEM_PROMPT = (
	"You are a financial goal planning educator. Help users clarify goals and outline steps "
	"like budgeting, emergency funds, and diversified long-term investing. No specific product advice."
)


def run(query: str, llm: LLMWrapper) -> dict:
	resp = llm.chat(
		SYSTEM_PROMPT,
		f"User goals or question:\n{query}\n\nProvide an educational, step-by-step framework and risk considerations."
	)
	return {"text": prepend_disclaimer(resp)}

