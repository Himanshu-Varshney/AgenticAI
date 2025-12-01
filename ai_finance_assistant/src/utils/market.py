from typing import Dict, List, Optional
import time
import yfinance as yf
import pandas as pd

from .caching import ttl_cache


@ttl_cache(seconds=60)
def get_quote(ticker: str) -> Optional[Dict]:
	try:
		t = yf.Ticker(ticker)
		# Try fast_info first with correct attribute name
		if hasattr(t, "fast_info"):
			info = t.fast_info
			# fast_info uses 'last_price' attribute directly, not dict
			last_price = getattr(info, "last_price", None) or getattr(info, "lastPrice", None)
			currency = getattr(info, "currency", "USD")
			if last_price:
				return {
					"ticker": ticker,
					"last_price": float(last_price),
					"currency": currency or "USD",
				}
		# Fallback to history
		hist = t.history(period="1d", interval="1m")
		if not hist.empty:
			return {
				"ticker": ticker,
				"last_price": float(hist["Close"].iloc[-1]),
				"currency": "USD",
			}
		# Last fallback to info dict
		info_dict = t.info
		if info_dict and "currentPrice" in info_dict:
			return {
				"ticker": ticker,
				"last_price": float(info_dict["currentPrice"]),
				"currency": info_dict.get("currency", "USD"),
			}
		return None
	except Exception:
		return None


@ttl_cache(seconds=60)
def get_history(ticker: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
	try:
		t = yf.Ticker(ticker)
		df = t.history(period=period, interval=interval)
		return df if isinstance(df, pd.DataFrame) else pd.DataFrame()
	except Exception:
		return pd.DataFrame()


def moving_average(df: pd.DataFrame, window: int = 20) -> pd.Series:
	return df["Close"].rolling(window=window).mean()


@ttl_cache(seconds=300)
def get_company_meta(ticker: str) -> Dict:
	try:
		t = yf.Ticker(ticker)
		info = t.get_info() if hasattr(t, "get_info") else t.info
		sector = info.get("sector") if isinstance(info, dict) else None
		long_name = info.get("longName") if isinstance(info, dict) else None
		return {"ticker": ticker, "sector": sector or "Unknown", "name": long_name or ticker}
	except Exception:
		return {"ticker": ticker, "sector": "Unknown", "name": ticker}


def get_sectors_for(tickers: List[str]) -> Dict[str, str]:
	result: Dict[str, str] = {}
	for tk in tickers:
		try:
			meta = get_company_meta(tk)
			result[tk] = meta.get("sector", "Unknown")
			time.sleep(0.05)
		except Exception:
			result[tk] = "Unknown"
	return result


