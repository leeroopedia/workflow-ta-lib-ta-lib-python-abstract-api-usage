"""
Core wrapper around the TA-Lib Abstract API Function objects.

Provides a simplified interface for creating, configuring, and running
abstract indicator functions with dict or DataFrame inputs.
"""

import logging
from collections import OrderedDict
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

try:
    import pandas as pd
except ImportError:
    pd = None

import talib
from talib.abstract import Function

logger = logging.getLogger(__name__)

InputData = Union[Dict[str, np.ndarray], "pd.DataFrame"]


def create_function(name: str, **parameters: Any) -> Function:
    """Create an Abstract API Function object by indicator name.

    Args:
        name: Indicator name (case-insensitive), e.g. 'sma', 'BBANDS', 'stoch'.
        **parameters: Optional indicator parameters to set immediately.

    Returns:
        A configured Function object ready for input assignment and execution.

    Raises:
        Exception: If the indicator name is not supported by TA-Lib.

    Example:
        >>> func = create_function('sma', timeperiod=20)
        >>> func = create_function('BBANDS', timeperiod=20, nbdevup=2, nbdevdn=2)
    """
    func = Function(name)
    if parameters:
        func.parameters = parameters
        logger.debug("Created %s with parameters: %s", name.upper(), parameters)
    else:
        logger.debug("Created %s with default parameters", name.upper())
    return func


def compute_indicator(
    name: str,
    input_data: InputData,
    parameters: Optional[Dict[str, Any]] = None,
    price: Optional[str] = None,
) -> Union[np.ndarray, List[np.ndarray]]:
    """Compute a single indicator in one call.

    This is the simplest way to use the Abstract API: specify the indicator
    name, provide input data, and optionally override parameters.

    Args:
        name: Indicator name (case-insensitive).
        input_data: Dict of numpy arrays keyed by price column name
            (e.g. {'open': ..., 'high': ..., 'low': ..., 'close': ..., 'volume': ...})
            or a pandas DataFrame with matching column names.
        parameters: Optional dict of indicator parameters to override defaults.
        price: For single-input indicators, which price column to use
            (defaults to 'close').

    Returns:
        A numpy array for single-output indicators, or a list of arrays
        for multi-output indicators.

    Example:
        >>> result = compute_indicator('sma', ohlcv_data, parameters={'timeperiod': 20})
        >>> upper, middle, lower = compute_indicator('bbands', ohlcv_data)
    """
    func = Function(name)
    if parameters:
        func.parameters = parameters

    kwargs = {}
    if price is not None:
        kwargs["price"] = price

    result = func(input_data, **kwargs)
    logger.info(
        "Computed %s (lookback=%d, output_names=%s)",
        name.upper(),
        func.lookback,
        func.output_names,
    )
    return result


def get_function_info(name: str) -> Dict[str, Any]:
    """Retrieve full metadata for an indicator via the Abstract API.

    The returned dict contains:
      - name, display_name, group
      - input_names: required input columns
      - parameters: default parameter values (OrderedDict)
      - output_names: names of output arrays
      - output_flags: flags for each output
      - function_flags: general flags

    Args:
        name: Indicator name (case-insensitive).

    Returns:
        Metadata dictionary.

    Example:
        >>> info = get_function_info('STOCH')
        >>> print(info['parameters'])
        OrderedDict([('fastk_period', 5), ...])
    """
    return Function(name).info


def get_available_functions() -> List[str]:
    """Return a flat list of all available indicator function names.

    Returns:
        Sorted list of 150+ indicator names.
    """
    return talib.get_functions()


def get_function_groups() -> Dict[str, List[str]]:
    """Return indicator names organized by functional group.

    Groups include: Overlap Studies, Momentum Indicators, Volume Indicators,
    Cycle Indicators, Price Transform, Volatility Indicators, Pattern
    Recognition, Statistic Functions, Math Operators, Math Transform.

    Returns:
        Dict mapping group name to list of function names.
    """
    return talib.get_function_groups()
