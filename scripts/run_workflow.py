#!/usr/bin/env python3
"""
Run the full Abstract API workflow end-to-end.

Demonstrates all five steps of the workflow:
  1. Prepare input data as dict or DataFrame
  2. Instantiate Function objects
  3. Configure parameters and assign inputs
  4. Execute and retrieve results
  5. Iterate or batch across multiple indicators

Usage:
    python scripts/run_workflow.py
    python scripts/run_workflow.py --config config/default.yaml
    python scripts/run_workflow.py --length 500 --format dataframe
    python scripts/run_workflow.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from src.data import generate_ohlcv, ohlcv_as_dataframe
from src.abstract_api import (
    create_function,
    compute_indicator,
    get_function_info,
    get_available_functions,
    get_function_groups,
    compute_multiple_indicators,
    compute_all_in_group,
)
from src.abstract_api.introspection import describe_function

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def step1_prepare_data(length: int, use_dataframe: bool):
    """Step 1: Prepare input data as dict or DataFrame."""
    logger.info("=" * 60)
    logger.info("STEP 1: Prepare Input Data")
    logger.info("=" * 60)

    if use_dataframe:
        data = ohlcv_as_dataframe(length=length)
        logger.info("Created pandas DataFrame with %d rows", len(data))
        logger.info("Columns: %s", list(data.columns))
        logger.info("Index type: %s", type(data.index).__name__)
        print(f"\nDataFrame head:\n{data.head()}\n")
    else:
        data = generate_ohlcv(length=length)
        logger.info("Created dict of numpy arrays with %d elements", length)
        logger.info("Keys: %s", list(data.keys()))
        for key, arr in data.items():
            print(f"  {key}: shape={arr.shape}, dtype={arr.dtype}, "
                  f"range=[{arr.min():.2f}, {arr.max():.2f}]")
        print()

    return data


def step2_instantiate_functions():
    """Step 2: Instantiate Function objects."""
    logger.info("=" * 60)
    logger.info("STEP 2: Instantiate Function Objects")
    logger.info("=" * 60)

    # Method 1: Dynamic construction by name
    sma = create_function("sma")
    logger.info("Created SMA via Function('sma')")

    # Method 2: With parameters
    bbands = create_function("bbands", timeperiod=20, nbdevup=2, nbdevdn=2)
    logger.info("Created BBANDS with custom parameters")

    # Method 3: Using pre-instantiated module-level objects
    from talib.abstract import RSI, STOCH
    logger.info("Imported pre-instantiated RSI and STOCH from talib.abstract")

    # Show function metadata
    for name in ["SMA", "BBANDS", "RSI", "STOCH"]:
        info = get_function_info(name)
        print(f"\n  {info['name']} ({info['display_name']})")
        print(f"    Group: {info['group']}")
        print(f"    Parameters: {dict(info['parameters'])}")
        print(f"    Outputs: {info['output_names']}")

    print()
    return sma, bbands


def step3_configure_and_assign(sma, bbands, data):
    """Step 3: Configure parameters and assign inputs."""
    logger.info("=" * 60)
    logger.info("STEP 3: Configure Parameters and Assign Inputs")
    logger.info("=" * 60)

    # Method 1: Set input arrays explicitly
    sma.set_input_arrays(data)
    logger.info("Assigned input arrays to SMA via set_input_arrays()")

    # Method 2: Set parameters via property
    sma.parameters = {"timeperiod": 20}
    logger.info("Set SMA timeperiod=20 via parameters property")
    print(f"  SMA parameters: {dict(sma.parameters)}")
    print(f"  SMA lookback: {sma.lookback}")

    # Method 3: BBANDS already has parameters from construction
    bbands.set_input_arrays(data)
    logger.info("Assigned input arrays to BBANDS")
    print(f"  BBANDS parameters: {dict(bbands.parameters)}")
    print(f"  BBANDS lookback: {bbands.lookback}")
    print()

    return sma, bbands


def step4_execute(sma, bbands, data):
    """Step 4: Execute and retrieve results."""
    logger.info("=" * 60)
    logger.info("STEP 4: Execute and Retrieve Results")
    logger.info("=" * 60)

    # Method 1: Call the function object directly (uses stored inputs)
    sma_result = sma()
    logger.info("SMA result: shape=%s, first valid at index %d",
                sma_result.shape if hasattr(sma_result, 'shape') else 'scalar',
                np.argmax(~np.isnan(sma_result)) if hasattr(sma_result, 'shape') else 0)

    # Method 2: Multi-output indicator
    upper, middle, lower = bbands()
    logger.info("BBANDS returned 3 arrays (upper, middle, lower)")

    # Method 3: One-shot compute with run()
    rsi_result = compute_indicator("RSI", data, parameters={"timeperiod": 14})
    logger.info("RSI computed via one-shot compute_indicator()")

    # Method 4: Pass data directly in the call
    macd, signal, hist = create_function("MACD")(data)
    logger.info("MACD computed by passing data in __call__")

    # Show sample values
    idx = -5  # last 5 values
    print(f"\n  Last 5 values:")
    print(f"    SMA(20):       {sma_result[idx:]}")
    print(f"    BBANDS upper:  {upper[idx:]}")
    print(f"    BBANDS middle: {middle[idx:]}")
    print(f"    BBANDS lower:  {lower[idx:]}")
    print(f"    RSI(14):       {rsi_result[idx:]}")
    print(f"    MACD:          {macd[idx:]}")
    print()

    return {
        "SMA_20": sma_result,
        "BBANDS_upper": upper,
        "BBANDS_middle": middle,
        "BBANDS_lower": lower,
        "RSI_14": rsi_result,
        "MACD": macd,
        "MACD_signal": signal,
        "MACD_hist": hist,
    }


def step5_batch(data):
    """Step 5: Iterate or batch across multiple indicators."""
    logger.info("=" * 60)
    logger.info("STEP 5: Iterate or Batch Across Multiple Indicators")
    logger.info("=" * 60)

    # Show available groups
    groups = get_function_groups()
    print(f"\n  Available groups ({len(groups)}):")
    for group_name, funcs in sorted(groups.items()):
        print(f"    {group_name}: {len(funcs)} functions")

    # Show total function count
    all_funcs = get_available_functions()
    print(f"\n  Total available indicators: {len(all_funcs)}")

    # Batch compute a custom set
    configs = [
        {"name": "SMA", "parameters": {"timeperiod": 10}, "label": "SMA_10"},
        {"name": "SMA", "parameters": {"timeperiod": 50}, "label": "SMA_50"},
        {"name": "EMA", "parameters": {"timeperiod": 20}, "label": "EMA_20"},
        {"name": "RSI", "parameters": {"timeperiod": 14}, "label": "RSI_14"},
        {"name": "WILLR", "parameters": {"timeperiod": 14}, "label": "WILLR_14"},
    ]
    results = compute_multiple_indicators(configs, data)
    print(f"\n  Batch computed {len(results)} custom indicators: {list(results.keys())}")

    # Compute all overlap studies
    overlap_results = compute_all_in_group("Overlap Studies", data)
    print(f"  Computed {len(overlap_results)} Overlap Studies: {list(overlap_results.keys())}")

    # Introspection example
    print(f"\n  Introspection example (STOCH):")
    print(describe_function("STOCH"))
    print()


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--length",
        type=int,
        default=200,
        help="Number of OHLCV bars to generate (default: 200)",
    )
    parser.add_argument(
        "--format",
        choices=["dict", "dataframe"],
        default="dict",
        help="Input data format: 'dict' or 'dataframe' (default: dict)",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML config file (optional)",
    )
    args = parser.parse_args()

    logger.info("Starting TA-Lib Abstract API Workflow")
    logger.info("Data length: %d, format: %s", args.length, args.format)

    use_dataframe = args.format == "dataframe"

    # Execute all 5 steps
    data = step1_prepare_data(args.length, use_dataframe)
    sma, bbands = step2_instantiate_functions()
    sma, bbands = step3_configure_and_assign(sma, bbands, data)
    results = step4_execute(sma, bbands, data)
    step5_batch(data)

    logger.info("Workflow completed successfully!")


if __name__ == "__main__":
    main()
