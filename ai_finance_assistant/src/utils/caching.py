import time
from functools import wraps
from typing import Any, Callable, Dict, Tuple


def ttl_cache(seconds: int = 60) -> Callable:
	def decorator(fn: Callable) -> Callable:
		cache: Dict[Tuple, Tuple[float, Any]] = {}

		@wraps(fn)
		def wrapper(*args, **kwargs):
			key = (args, tuple(sorted(kwargs.items())))
			now = time.time()
			if key in cache:
				ts, val = cache[key]
				if now - ts <= seconds:
					return val
			val = fn(*args, **kwargs)
			cache[key] = (now, val)
			return val

		return wrapper

	return decorator


