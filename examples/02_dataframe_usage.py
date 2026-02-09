#!/usr/bin/env python3
"""
Example 2: Using the Abstract API with pandas DataFrames

When you pass a DataFrame as input, the Abstract API automatically
selects the correct columns and returns results with named outputs.
"""

import numpy as np
import pandas as pd
from talib.abstract import Function

# Create a DataFrame with OHLCV columns
np.random.seed(42)
n = 100
df = pd.DataFrame(
    {
        "open": np.cumsum(np.random.randn(n)) + 100,
        "high": np.cumsum(np.random.randn(n)) + 101,
        "low": np.cumsum(np.random.randn(n)) + 99,
        "close": np.cumsum(np.random.randn(n)) + 100,
        "volume": np.random.randint(100_000, 1_000_000, size=n).astype(float),
    },
    index=pd.date_range("2024-01-01", periods=n, freq="B"),
)

# Fix OHLC ordering
df["high"] = df[["open", "high", "close"]].max(axis=1) + 0.5
df["low"] = df[["open", "low", "close"]].min(axis=1) - 0.5

print("Input DataFrame:")
print(df.head())
print()

# --- Single-output indicator: returns a pandas Series ---
sma_func = Function("SMA")
sma_result = sma_func(df, timeperiod=20)
# Note: when using the .outputs property with a DataFrame, you get named output
sma_func.set_input_arrays(df)
sma_func.parameters = {"timeperiod": 20}
outputs = sma_func.outputs
print(f"SMA outputs type: {type(outputs)}")
print(f"SMA last 3:\n{outputs.tail(3) if hasattr(outputs, 'tail') else outputs[-3:]}\n")

# --- Multi-output indicator: returns a DataFrame with named columns ---
stoch_func = Function("STOCH")
stoch_func.set_input_arrays(df)
outputs = stoch_func.outputs
print(f"STOCH outputs type: {type(outputs)}")
if isinstance(outputs, pd.DataFrame):
    print(f"STOCH columns: {list(outputs.columns)}")
    print(outputs.tail(3))
elif isinstance(outputs, list):
    for i, out in enumerate(outputs):
        print(f"  Output {i}: {out[-3:]}")
print()

# --- Build a result DataFrame ---
result_df = pd.DataFrame(index=df.index)
result_df["close"] = df["close"]
result_df["SMA_20"] = Function("SMA")(df, timeperiod=20)
result_df["RSI_14"] = Function("RSI")(df, timeperiod=14)

upper, middle, lower = Function("BBANDS")(df, timeperiod=20, nbdevup=2, nbdevdn=2)
result_df["BB_upper"] = upper
result_df["BB_middle"] = middle
result_df["BB_lower"] = lower

print("Result DataFrame (last 5 rows):")
print(result_df.tail())
