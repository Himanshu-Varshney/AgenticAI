from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class Message(BaseModel):
	role: str
	content: str


class ConversationState(BaseModel):
	messages: List[Message] = Field(default_factory=list)
	route: Optional[str] = None
	user_profile: Dict[str, Any] = Field(default_factory=dict)
	context_docs: List[str] = Field(default_factory=list)


