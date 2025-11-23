DISCLAIMER = (
	"Educational use only. Not investment advice. "
	"Consider your circumstances and consult a licensed professional."
)


def prepend_disclaimer(text: str) -> str:
	return f"{DISCLAIMER}\n\n{text}"


