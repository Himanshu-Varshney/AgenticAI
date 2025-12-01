from typing import Any, Dict
import os
import yaml
from langgraph.graph import StateGraph, END

from ..core.state import ConversationState, Message
from ..core.router import heuristic_route
from ..core.llm import LLMWrapper
from ..core.logging import get_logger
from .tools import run_agent


logger = get_logger(__name__)


def load_config() -> dict:
	cfg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config.yaml")
	with open(cfg_path, "r", encoding="utf-8") as f:
		return yaml.safe_load(f)


def make_llm() -> LLMWrapper:
	cfg = load_config()
	return LLMWrapper(
		model_provider=cfg["app"]["model_provider"],
		model_name=cfg["app"]["model_name"],
		embedding_model=cfg["app"]["embedding_model"],
	)


def router_node(state: ConversationState) -> ConversationState:
	if not state.messages:
		return state
	user_msg = state.messages[-1].content
	route = heuristic_route(user_msg)
	state.route = route
	return state


def agent_node(state: ConversationState) -> ConversationState:
	if not state.messages:
		return state
	cfg = load_config()
	llm = make_llm()
	user_msg = state.messages[-1].content
	extras: Dict[str, Any] = state.user_profile.get("extras", {})
	result = run_agent(state.route or "finance_qa", user_msg, llm, extras=extras)
	text = result.get("text", "")
	state.messages.append(Message(role="assistant", content=text))
	return state


def build_graph():
	builder = StateGraph(ConversationState)
	builder.add_node("router", router_node)
	builder.add_node("agent", agent_node)
	builder.set_entry_point("router")
	builder.add_edge("router", "agent")
	builder.add_edge("agent", END)
	return builder.compile()


def run_once(user_text: str, user_profile: Dict[str, Any] | None = None) -> str:
	graph = build_graph()
	state = ConversationState(messages=[Message(role="user", content=user_text)], user_profile=user_profile or {})
	result = graph.invoke(state)
	messages = result.get("messages", [])
	last = messages[-1].content if messages else ""
	return last


