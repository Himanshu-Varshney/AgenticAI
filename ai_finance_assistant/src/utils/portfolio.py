from typing import Dict, List, Tuple
import pandas as pd
import numpy as np

from .market import get_history, get_sectors_for


def normalize_holdings(raw: Dict[str, float]) -> Dict[str, float]:
	total = sum(v for v in raw.values() if v > 0)
	if total <= 0:
		return {}
	return {k.upper(): v / total for k, v in raw.items() if v > 0}


def compute_portfolio_metrics(holdings_value: Dict[str, float]) -> Dict:
	weights = normalize_holdings(holdings_value)
	tickers = list(weights.keys())
	if not tickers:
		return {"weights": {}, "expected_volatility": None, "sector_allocation": {}}
	# Price history
	hists = []
	for tk in tickers:
		df = get_history(tk, period="1y", interval="1d")
		if df.empty:
			continue
		df = df[["Close"]].rename(columns={"Close": tk})
		hists.append(df)
	if not hists:
		return {"weights": weights, "expected_volatility": None, "sector_allocation": {}}
	prices = pd.concat(hists, axis=1).dropna()
	if prices.empty:
		return {"weights": weights, "expected_volatility": None, "sector_allocation": {}}
	rets = prices.pct_change().dropna()
	w_vec = np.array([weights[tk] for tk in prices.columns])
	cov = rets.cov().values
	vol = float(np.sqrt(w_vec.T @ cov @ w_vec) * np.sqrt(252))
	sectors = get_sectors_for(tickers)
	sector_alloc: Dict[str, float] = {}
	for tk, w in weights.items():
		sector = sectors.get(tk, "Unknown")
		sector_alloc[sector] = sector_alloc.get(sector, 0.0) + w
	return {"weights": weights, "expected_volatility": vol, "sector_allocation": sector_alloc}


