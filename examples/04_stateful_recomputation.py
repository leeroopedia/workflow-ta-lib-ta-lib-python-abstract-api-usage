#!/usr/bin/env python3
"""
Example 4: Stateful Function Objects and Parameter Management

Demonstrates how Function objects maintain state — parameters and
inputs persist between calls, enabling efficient recomputation with
different settings without recreating objects.
"""

import numpy as np
from talib.abstract import Function

# Generate sample data
np.random.seed(42)
n = 200
close = np.cumsum(np.random.randn(n) * 0.5) + 100
data = {
    "open": close + np.random.randn(n) * 0.3,
    "high": close + np.abs(np.random.randn(n)),
    "low": close - np.abs(np.random.randn(n)),
    "close": close,
    "volume": (np.random.random(n) * 1_000_000).astype(np.float64),
}

# --- Stateful parameter management ---
sma = Function("SMA")

# Set inputs once
sma.set_input_arrays(data)

# Compute with different timeperiods without re-assigning inputs
sma.parameters = {"timeperiod": 10}
result_10 = sma()
print(f"SMA(10) last value: {result_10[-1]:.4f}")

sma.parameters = {"timeperiod": 20}
result_20 = sma()
print(f"SMA(20) last value: {result_20[-1]:.4f}")

sma.parameters = {"timeperiod": 50}
result_50 = sma()
print(f"SMA(50) last value: {result_50[-1]:.4f}")

# Parameters persist — calling again uses the same timeperiod=50
result_50_again = sma()
assert np.array_equal(result_50[~np.isnan(result_50)], result_50_again[~np.isnan(result_50_again)])
print("\nConfirmed: parameters persist between calls")

# --- Override parameters per-call without changing stored state ---
sma.parameters = {"timeperiod": 10}
print(f"\nStored timeperiod: {sma.parameters['timeperiod']}")

# Pass timeperiod=30 as an override — does NOT change the stored value
result_override = sma(timeperiod=30)
print(f"Override with timeperiod=30, last value: {result_override[-1]:.4f}")
print(f"Stored timeperiod after override: {sma.parameters['timeperiod']}")

# --- Use run() to provide new data ---
print("\n--- Using run() with new data ---")
new_data = {k: v * 1.1 for k, v in data.items()}  # scaled data
sma.parameters = {"timeperiod": 20}
result_new = sma.run(new_data)
print(f"SMA(20) on new data, last value: {result_new[-1]:.4f}")

# --- Inspect lookback for different parameter sets ---
print("\n--- Lookback values ---")
bbands = Function("BBANDS")
for tp in [5, 10, 20, 50]:
    bbands.parameters = {"timeperiod": tp}
    print(f"  BBANDS(timeperiod={tp:2d}): lookback = {bbands.lookback}")
