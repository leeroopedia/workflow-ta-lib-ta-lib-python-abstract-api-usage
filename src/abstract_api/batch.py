"""
Batch computation utilities for running multiple indicators at once.

Leverages the Abstract API's uniform interface to dynamically instantiate
and compute indicators by name, enabling dashboard-style bulk analysis.
"""

import logging
from typing import Any, Dict, List, Optional, Union

import numpy as np

try:
    import pandas as pd
except ImportError:
    pd = None

import talib
from talib.abstract import Function

logger = logging.getLogger(__name__)

InputData = Union[Dict[str, np.ndarray], "pd.DataFrame"]


def compute_all_in_group(
    group_name: str,
    input_data: InputData,
    skip_on_error: bool = True,
) -> Dict[str, Any]:
    """Compute every indicator in a named function group.

    Args:
        group_name: Name of the group, e.g. 'Momentum Indicators',
            'Overlap Studies'. Use ``talib.get_function_groups().keys()``
            for a full list.
        input_data: OHLCV data as dict or DataFrame.
        skip_on_error: If True (default), skip indicators that fail
            (e.g. due to missing input columns) and log a warning
            instead of raising.

    Returns:
        Dict mapping indicator name to its output (array or list of arrays).

    Example:
        >>> results = compute_all_in_group('Momentum Indicators', ohlcv)
        >>> print(results.keys())
    """
    groups = talib.get_function_groups()
    if group_name not in groups:
        available = ", ".join(sorted(groups.keys()))
        raise ValueError(
            f"Unknown group '{group_name}'. Available groups: {available}"
        )

    func_names = groups[group_name]
    results: Dict[str, Any] = {}

    for name in func_names:
        try:
            func = Function(name)
            result = func(input_data)
            results[name] = result
            logger.debug("Computed %s successfully", name)
        except Exception as exc:
            if skip_on_error:
                logger.warning("Skipped %s: %s", name, exc)
            else:
                raise

    logger.info(
        "Computed %d/%d indicators in group '%s'",
        len(results),
        len(func_names),
        group_name,
    )
    return results


def compute_multiple_indicators(
    indicator_configs: List[Dict[str, Any]],
    input_data: InputData,
    skip_on_error: bool = True,
) -> Dict[str, Any]:
    """Compute a custom list of indicators with specified parameters.

    Each config dict should have:
      - 'name' (str): indicator name
      - 'parameters' (dict, optional): parameter overrides
      - 'label' (str, optional): custom key for the result dict;
        defaults to the indicator name.

    Args:
        indicator_configs: List of indicator specification dicts.
        input_data: OHLCV data as dict or DataFrame.
        skip_on_error: If True, skip failed indicators with a warning.

    Returns:
        Dict mapping label to output.

    Example:
        >>> configs = [
        ...     {'name': 'SMA', 'parameters': {'timeperiod': 10}, 'label': 'SMA_10'},
        ...     {'name': 'SMA', 'parameters': {'timeperiod': 20}, 'label': 'SMA_20'},
        ...     {'name': 'RSI', 'parameters': {'timeperiod': 14}},
        ... ]
        >>> results = compute_multiple_indicators(configs, ohlcv)
    """
    results: Dict[str, Any] = {}

    for config in indicator_configs:
        name = config["name"]
        params = config.get("parameters", {})
        label = config.get("label", name)

        try:
            func = Function(name)
            if params:
                func.parameters = params
            result = func(input_data)
            results[label] = result
            logger.debug("Computed %s (label=%s)", name, label)
        except Exception as exc:
            if skip_on_error:
                logger.warning("Skipped %s (label=%s): %s", name, label, exc)
            else:
                raise

    logger.info("Computed %d/%d indicators", len(results), len(indicator_configs))
    return results
