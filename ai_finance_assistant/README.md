# AI Finance Assistant (Educational)

Educational-only multi-agent assistant for financial literacy with:
- Six specialized agents (Finance Q&A, Portfolio Analysis, Market Analysis, Goal Planning, News Synthesizer, Tax Education)
- LangGraph workflow routing and state
- RAG over curated articles (ChromaDB)
- Real-time market data via yfinance
- Streamlit web UI (Chat, Portfolio, Market tabs)

IMPORTANT DISCLAIMER
This project is for educational purposes only. It does NOT provide financial advice. Always do your own research and consult a licensed professional for investment decisions.

Project Structure

```
ai_finance_assistant/
├── src/
│   ├── agents/
│   ├── core/
│   ├── data/
│   │   └── articles/
│   ├── rag/
│   ├── utils/
│   ├── web_app/
│   └── workflow/
├── tests/
├── config.yaml
├── requirements.txt
└── README.md
```

Prerequisites
- Python 3.10+
- Optional: OPENAI_API_KEY set in environment (recommended for best results)

Setup

```bash
python -m venv .venv
.\.venv\Scripts\activate  # Windows PowerShell
pip install -r ai_finance_assistant/requirements.txt
```

Index Sample Articles (first run only)

```bash
python -m ai_finance_assistant.src.rag.indexer
```

Run the App

```bash
streamlit run ai_finance_assistant/src/web_app/app.py
```

Configuration
- Update `config.yaml` for model provider, embeddings, and RAG parameters.
- Provider keys should be placed in environment variables (e.g., `OPENAI_API_KEY`).

Testing

```bash
pytest -q
```

Notes
- If no OpenAI key is provided, the app falls back to a simple heuristic router and a stub LLM for basic functionality. RAG will use local embeddings (Sentence Transformers).
*** End Patch  }>>>

