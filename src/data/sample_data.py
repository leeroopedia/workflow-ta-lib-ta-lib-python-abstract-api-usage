"""
Generate synthetic OHLCV data for demonstration and testing.

Produces realistic-looking price data using a geometric random walk
so that examples can be run immediately without external data files.
"""

from typing import Dict, Optional

import numpy as np

try:
    import pandas as pd
except ImportError:
    pd = None


def generate_ohlcv(
    length: int = 200,
    start_price: float = 100.0,
    seed: Optional[int] = 42,
) -> Dict[str, np.ndarray]:
    """Generate synthetic OHLCV data as a dict of numpy arrays.

    Uses a geometric random walk to create realistic price movements
    where open/high/low/close have proper OHLC ordering.

    Args:
        length: Number of bars to generate.
        start_price: Starting close price.
        seed: Random seed for reproducibility. Pass None for random data.

    Returns:
        Dict with keys 'open', 'high', 'low', 'close', 'volume', each
        mapping to a float64 numpy array of the given length.
    """
    rng = np.random.default_rng(seed)

    # Generate close prices via geometric random walk
    returns = rng.normal(loc=0.0002, scale=0.015, size=length)
    close = start_price * np.cumprod(1 + returns)

    # Derive OHLC from close with realistic intra-bar ranges
    spread = close * rng.uniform(0.005, 0.025, size=length)
    high = close + spread * rng.uniform(0.3, 1.0, size=length)
    low = close - spread * rng.uniform(0.3, 1.0, size=length)

    # Open is between low and high, biased toward previous close
    open_ = np.empty(length)
    open_[0] = start_price
    open_[1:] = close[:-1] + rng.normal(0, 0.002, size=length - 1) * close[:-1]
    open_ = np.clip(open_, low, high)

    # Volume with some variance
    base_volume = 1_000_000
    volume = rng.lognormal(mean=np.log(base_volume), sigma=0.5, size=length)

    return {
        "open": open_.astype(np.float64),
        "high": high.astype(np.float64),
        "low": low.astype(np.float64),
        "close": close.astype(np.float64),
        "volume": volume.astype(np.float64),
    }


def ohlcv_as_dataframe(
    length: int = 200,
    start_price: float = 100.0,
    seed: Optional[int] = 42,
) -> "pd.DataFrame":
    """Generate synthetic OHLCV data as a pandas DataFrame.

    Args:
        length: Number of bars to generate.
        start_price: Starting close price.
        seed: Random seed for reproducibility.

    Returns:
        DataFrame with columns 'open', 'high', 'low', 'close', 'volume'
        and a DatetimeIndex.

    Raises:
        ImportError: If pandas is not installed.
    """
    if pd is None:
        raise ImportError("pandas is required for DataFrame output. Install with: pip install pandas")

    data = generate_ohlcv(length=length, start_price=start_price, seed=seed)
    index = pd.date_range("2024-01-01", periods=length, freq="B")
    return pd.DataFrame(data, index=index)
