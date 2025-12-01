import os
import sys
import yaml
from typing import Dict
from dotenv import load_dotenv

import streamlit as st
import plotly.express as px
import pandas as pd

# Ensure repository root on sys.path for direct execution
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if REPO_ROOT not in sys.path:
	sys.path.append(REPO_ROOT)

# Load environment variables from .env file
load_dotenv(os.path.join(REPO_ROOT, "ai_finance_assistant", ".env"))

from ai_finance_assistant.src.workflow.graph import run_once  # noqa: E402
from ai_finance_assistant.src.utils.portfolio import compute_portfolio_metrics  # noqa: E402
from ai_finance_assistant.src.utils.market import get_quote, get_history, moving_average  # noqa: E402


def load_config() -> dict:
	cfg_path = os.path.join(REPO_ROOT, "ai_finance_assistant", "config.yaml")
	with open(cfg_path, "r", encoding="utf-8") as f:
		return yaml.safe_load(f)


cfg = load_config()
st.set_page_config(page_title=cfg["app"]["project_name"], layout="wide")
st.title(cfg["app"]["project_name"])
st.caption(cfg["disclaimer"]["text"])

tabs = st.tabs(["Chat", "Portfolio Analysis", "Market Overview"])

with tabs[0]:
	st.subheader("Conversational Assistant")
	if "chat_history" not in st.session_state:
		st.session_state.chat_history = []

	for role, content in st.session_state.chat_history:
		with st.chat_message(role):
			st.markdown(content)

	if prompt := st.chat_input("Ask about finance, markets, taxes, or planning..."):
		st.session_state.chat_history.append(("user", prompt))
		with st.chat_message("user"):
			st.markdown(prompt)
		# Optionally pass portfolio holdings in user_profile for deeper analysis
		user_profile = {"extras": {"holdings": st.session_state.get("portfolio_holdings") or {}}}
		reply = run_once(prompt, user_profile=user_profile)
		st.session_state.chat_history.append(("assistant", reply))
		with st.chat_message("assistant"):
			st.markdown(reply)

with tabs[1]:
	st.subheader("Portfolio Analysis (Educational)")
	st.caption("Provide approximate position values (not recommendations).")
	col1, col2 = st.columns(2)
	default_json = "{\n  \"AAPL\": 5000,\n  \"MSFT\": 3000,\n  \"VOO\": 2000\n}"
	with col1:
		raw = st.text_area("Holdings as JSON mapping {ticker: value}", value=default_json, height=180)
	with col2:
		st.info("Tip: Values can be dollars or relative sizes. They will be normalized to weights.")

	try:
		holdings: Dict[str, float] = {}
		if raw.strip():
			holdings = yaml.safe_load(raw)  # YAML superset allows JSON
			if not isinstance(holdings, dict):
				st.error("Please provide a mapping of {ticker: numeric_value}.")
				holdings = {}
	except Exception as e:
		st.error(f"Invalid input: {e}")
		holdings = {}

	if st.button("Analyze Portfolio"):
		st.session_state["portfolio_holdings"] = holdings
		metrics = compute_portfolio_metrics(holdings)
		st.write("Weights:", metrics.get("weights"))
		st.write("Estimated annualized volatility:", metrics.get("expected_volatility"))
		sector_alloc = metrics.get("sector_allocation", {})
		if sector_alloc:
			df = pd.DataFrame({"sector": list(sector_alloc.keys()), "weight": list(sector_alloc.values())})
			fig = px.pie(df, names="sector", values="weight", title="Sector Allocation")
			st.plotly_chart(fig, use_container_width=True)

with tabs[2]:
	st.subheader("Market Overview")
	ticker_input = st.text_input("Tickers (comma-separated)", value="AAPL, MSFT, GOOGL")
	if st.button("Show Quotes and Charts"):
		tickers = [t.strip().upper() for t in ticker_input.split(",") if t.strip()]
		cols = st.columns(min(3, len(tickers)) or 1)
		for i, tk in enumerate(tickers):
			q = get_quote(tk)
			with cols[i % len(cols)]:
				if q:
					st.metric(f"{tk} Last Price", f"{q['last_price']:.2f} {q.get('currency','')}")
				else:
					st.warning(f"{tk}: quote unavailable")
		for tk in tickers:
			df = get_history(tk, period=cfg["market"]["default_period"], interval=cfg["market"]["default_interval"])
			if df.empty:
				st.warning(f"{tk}: no data")
				continue
			df = df.tail(250)
			df["MA20"] = moving_average(df, 20)
			df["MA50"] = moving_average(df, 50)
			fig = px.line(df.reset_index(), x="Date", y=["Close", "MA20", "MA50"], title=f"{tk} Price with Moving Averages")
			st.plotly_chart(fig, use_container_width=True)


