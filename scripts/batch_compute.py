#!/usr/bin/env python3
"""
Batch-compute indicators using the Abstract API.

Demonstrates computing all indicators in a group, or a custom list
defined in a YAML config file, using the batch computation utilities.

Usage:
    python scripts/batch_compute.py --group "Momentum Indicators"
    python scripts/batch_compute.py --config config/default.yaml
    python scripts/batch_compute.py --all-groups
    python scripts/batch_compute.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from src.data import generate_ohlcv
from src.abstract_api import (
    get_function_groups,
    compute_all_in_group,
    compute_multiple_indicators,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def print_results(results: dict) -> None:
    """Print a summary of computed indicator results."""
    for name, output in results.items():
        if isinstance(output, (list, tuple)):
            shapes = [f"{arr.shape}" for arr in output]
            print(f"  {name:20s} -> {len(output)} outputs: {', '.join(shapes)}")
        elif hasattr(output, "shape"):
            last_val = output[~np.isnan(output)][-1] if np.any(~np.isnan(output)) else float("nan")
            print(f"  {name:20s} -> shape={output.shape}, last_value={last_val:.4f}")
        else:
            print(f"  {name:20s} -> {output}")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--group",
        type=str,
        default=None,
        help="Compute all indicators in this group",
    )
    parser.add_argument(
        "--all-groups",
        action="store_true",
        help="Compute all indicators across all groups",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML config with indicator definitions",
    )
    parser.add_argument(
        "--length",
        type=int,
        default=200,
        help="Number of OHLCV bars to generate (default: 200)",
    )
    args = parser.parse_args()

    # Generate data
    data = generate_ohlcv(length=args.length)
    logger.info("Generated %d bars of OHLCV data", args.length)

    if args.config:
        try:
            import yaml
        except ImportError:
            logger.error("PyYAML required for config mode. Install with: pip install pyyaml")
            sys.exit(1)

        config_path = Path(args.config)
        with open(config_path) as f:
            config = yaml.safe_load(f)

        indicator_configs = config.get("indicators", [])
        if indicator_configs:
            logger.info("Computing %d indicators from config", len(indicator_configs))
            results = compute_multiple_indicators(indicator_configs, data)
            print(f"\nResults ({len(results)} indicators):")
            print_results(results)
        return

    if args.all_groups:
        groups = get_function_groups()
        total = 0
        for group_name in sorted(groups.keys()):
            results = compute_all_in_group(group_name, data)
            total += len(results)
            print(f"\n{group_name} ({len(results)} computed):")
            print_results(results)
        logger.info("Total indicators computed: %d", total)
        return

    if args.group:
        results = compute_all_in_group(args.group, data)
        print(f"\n{args.group} ({len(results)} indicators):")
        print_results(results)
        return

    # Default: compute a small set of common indicators
    configs = [
        {"name": "SMA", "parameters": {"timeperiod": 20}, "label": "SMA_20"},
        {"name": "EMA", "parameters": {"timeperiod": 20}, "label": "EMA_20"},
        {"name": "RSI", "parameters": {"timeperiod": 14}, "label": "RSI_14"},
        {"name": "BBANDS", "label": "BBANDS"},
        {"name": "MACD", "label": "MACD"},
    ]
    results = compute_multiple_indicators(configs, data)
    print(f"\nDefault indicator set ({len(results)} indicators):")
    print_results(results)


if __name__ == "__main__":
    main()
