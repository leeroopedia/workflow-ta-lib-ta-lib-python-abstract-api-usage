#!/usr/bin/env python3
"""
Example 3: Iterating and Batching Across Multiple Indicators

Shows how to leverage the Abstract API's uniform interface to
dynamically discover, instantiate, and compute indicators by name.
"""

import numpy as np
import talib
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
    "volume": (np.random.random(n) * 1_000_000 + 500_000).astype(np.float64),
}

# --- List all available function groups ---
groups = talib.get_function_groups()
print("Available function groups:")
for group_name, func_names in sorted(groups.items()):
    print(f"  {group_name}: {len(func_names)} indicators")
print()

# --- Iterate over a specific group ---
print("Computing all Overlap Studies:")
for func_name in groups["Overlap Studies"]:
    try:
        func = Function(func_name)
        result = func(data)
        if isinstance(result, (list, tuple)):
            print(f"  {func_name:15s} -> {len(result)} outputs")
        else:
            last_val = result[~np.isnan(result)]
            val_str = f"{last_val[-1]:.4f}" if len(last_val) > 0 else "NaN"
            print(f"  {func_name:15s} -> last={val_str}")
    except Exception as e:
        print(f"  {func_name:15s} -> skipped: {e}")
print()

# --- Compute multiple parameter variations ---
print("SMA with different timeperiods:")
for period in [5, 10, 20, 50]:
    func = Function("SMA")
    result = func(data, timeperiod=period)
    valid = result[~np.isnan(result)]
    print(f"  SMA({period:2d}): last={valid[-1]:.4f}, lookback={func.lookback}")
print()

# --- Dynamic indicator screening ---
print("Screening momentum indicators (last values):")
momentum_funcs = groups["Momentum Indicators"]
results = {}
for func_name in momentum_funcs:
    try:
        func = Function(func_name)
        result = func(data)
        if isinstance(result, (list, tuple)):
            # Take the first output for multi-output indicators
            arr = result[0]
        else:
            arr = result
        valid = arr[~np.isnan(arr)]
        if len(valid) > 0:
            results[func_name] = valid[-1]
    except Exception:
        pass

for name, value in sorted(results.items()):
    print(f"  {name:15s}: {value:.4f}")
