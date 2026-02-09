"""
Introspection utilities for exploring TA-Lib function metadata.

Wraps the Abstract API's info, input_names, parameters, and output_names
properties into user-friendly helper functions for discovery and debugging.
"""

import logging
from collections import OrderedDict
from typing import Any, Dict, List

from talib.abstract import Function

logger = logging.getLogger(__name__)


def describe_function(name: str) -> str:
    """Return a human-readable summary of an indicator function.

    Args:
        name: Indicator name (case-insensitive).

    Returns:
        Multi-line string describing the function's group, inputs,
        parameters, outputs, and flags.

    Example:
        >>> print(describe_function('BBANDS'))
        BBANDS - Bollinger Bands
        Group: Overlap Studies
        ...
    """
    func = Function(name)
    info = func.info

    lines = [
        f"{info['name']} - {info['display_name']}",
        f"  Group: {info['group']}",
        f"  Lookback: {func.lookback}",
        "",
        "  Inputs:",
    ]

    for input_key, input_val in info["input_names"].items():
        if isinstance(input_val, list):
            lines.append(f"    {input_key}: {', '.join(input_val)}")
        else:
            lines.append(f"    {input_key}: {input_val}")

    lines.append("")
    lines.append("  Parameters:")
    for param_name, param_default in info["parameters"].items():
        lines.append(f"    {param_name}: {param_default}")

    lines.append("")
    lines.append("  Outputs:")
    for output_name in info["output_names"]:
        flags = info["output_flags"].get(output_name, [])
        flag_str = f" ({', '.join(flags)})" if flags else ""
        lines.append(f"    {output_name}{flag_str}")

    if info.get("function_flags"):
        lines.append("")
        lines.append(f"  Flags: {', '.join(info['function_flags'])}")

    return "\n".join(lines)


def list_parameters(name: str) -> OrderedDict:
    """Return the default parameters for an indicator.

    Args:
        name: Indicator name (case-insensitive).

    Returns:
        OrderedDict of parameter names to default values.

    Example:
        >>> list_parameters('STOCH')
        OrderedDict([('fastk_period', 5), ('slowk_period', 3), ...])
    """
    return Function(name).parameters


def list_input_requirements(name: str) -> OrderedDict:
    """Return the input column requirements for an indicator.

    The returned OrderedDict maps logical input names to their default
    price column bindings. For example:
      - Single-input: ``OrderedDict([('price', 'close')])``
      - Multi-input:  ``OrderedDict([('prices', ['high', 'low', 'close'])])``

    Args:
        name: Indicator name (case-insensitive).

    Returns:
        OrderedDict of input names to column bindings.

    Example:
        >>> list_input_requirements('STOCH')
        OrderedDict([('prices', ['high', 'low', 'close'])])
    """
    return Function(name).input_names
