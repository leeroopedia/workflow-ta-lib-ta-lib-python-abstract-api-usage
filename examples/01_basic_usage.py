#!/usr/bin/env python3
"""
Example 1: Basic Abstract API Usage

Demonstrates the simplest way to use the TA-Lib Abstract API:
create a Function by name, pass input data, and get results.
"""

import numpy as np
from talib.abstract import Function

# Create OHLCV data as a dict of numpy arrays
data = {
    "open": np.random.random(100).astype(np.float64) + 50,
    "high": np.random.random(100).astype(np.float64) + 51,
    "low": np.random.random(100).astype(np.float64) + 49,
    "close": np.random.random(100).astype(np.float64) + 50,
    "volume": (np.random.random(100) * 1_000_000).astype(np.float64),
}

# --- Method 1: Create and call in separate steps ---
sma = Function("sma")
result = sma(data, timeperiod=10)
print(f"SMA(10) last 5 values: {result[-5:]}")

# --- Method 2: One-liner with parameters ---
rsi = Function("RSI")(data, timeperiod=14)
print(f"RSI(14) last 5 values: {rsi[-5:]}")

# --- Method 3: Multi-output indicator ---
upper, middle, lower = Function("BBANDS")(data, timeperiod=20, nbdevup=2, nbdevdn=2)
print(f"BBANDS upper[-1]: {upper[-1]:.4f}")
print(f"BBANDS middle[-1]: {middle[-1]:.4f}")
print(f"BBANDS lower[-1]: {lower[-1]:.4f}")

# --- Method 4: Use a different price column ---
sma_open = Function("SMA")(data, timeperiod=10, price="open")
print(f"SMA(10) on 'open' last value: {sma_open[-1]:.4f}")

# --- Method 5: Inspect function metadata ---
stoch = Function("STOCH")
print(f"\nSTOCH info:")
print(f"  Display name: {stoch.info['display_name']}")
print(f"  Group: {stoch.info['group']}")
print(f"  Parameters: {dict(stoch.parameters)}")
print(f"  Input names: {dict(stoch.input_names)}")
print(f"  Output names: {stoch.output_names}")
print(f"  Lookback: {stoch.lookback}")
