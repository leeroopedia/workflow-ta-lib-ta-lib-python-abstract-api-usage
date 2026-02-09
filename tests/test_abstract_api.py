"""
Tests for the Abstract API wrapper functions.

Validates that the wrapper layer correctly delegates to TA-Lib's
abstract API and that batch/introspection utilities work as expected.
"""

import numpy as np
import pytest

from src.abstract_api import (
    create_function,
    compute_indicator,
    get_function_info,
    get_available_functions,
    get_function_groups,
    compute_multiple_indicators,
    compute_all_in_group,
)
from src.abstract_api.introspection import (
    describe_function,
    list_parameters,
    list_input_requirements,
)
from src.data import generate_ohlcv


@pytest.fixture
def ohlcv_data():
    return generate_ohlcv(length=200, seed=42)


class TestFunctionWrapper:
    def test_create_function(self):
        func = create_function("sma", timeperiod=10)
        assert func.parameters["timeperiod"] == 10
        assert func.info["name"] == "SMA"

    def test_create_function_case_insensitive(self):
        func = create_function("bbands")
        assert func.info["name"] == "BBANDS"

    def test_create_function_invalid_name(self):
        with pytest.raises(Exception):
            create_function("NOT_A_REAL_INDICATOR")

    def test_compute_indicator_single_output(self, ohlcv_data):
        result = compute_indicator("SMA", ohlcv_data, parameters={"timeperiod": 10})
        assert isinstance(result, np.ndarray)
        assert len(result) == 200
        # First 9 values should be NaN (lookback = timeperiod - 1)
        assert np.all(np.isnan(result[:9]))
        assert not np.isnan(result[9])

    def test_compute_indicator_multi_output(self, ohlcv_data):
        result = compute_indicator("BBANDS", ohlcv_data)
        assert isinstance(result, tuple)
        assert len(result) == 3
        for arr in result:
            assert isinstance(arr, np.ndarray)
            assert len(arr) == 200

    def test_compute_indicator_price_override(self, ohlcv_data):
        result_close = compute_indicator("SMA", ohlcv_data, parameters={"timeperiod": 10})
        result_open = compute_indicator(
            "SMA", ohlcv_data, parameters={"timeperiod": 10}, price="open"
        )
        # Results should differ since they use different price columns
        assert not np.array_equal(
            result_close[~np.isnan(result_close)],
            result_open[~np.isnan(result_open)],
        )

    def test_get_function_info(self):
        info = get_function_info("STOCH")
        assert info["name"] == "STOCH"
        assert "parameters" in info
        assert "input_names" in info
        assert "output_names" in info
        assert info["output_names"] == ["slowk", "slowd"]

    def test_get_available_functions(self):
        funcs = get_available_functions()
        assert isinstance(funcs, list)
        assert len(funcs) > 100
        assert "SMA" in funcs
        assert "RSI" in funcs

    def test_get_function_groups(self):
        groups = get_function_groups()
        assert isinstance(groups, dict)
        assert "Momentum Indicators" in groups
        assert "Overlap Studies" in groups
        assert "RSI" in groups["Momentum Indicators"]


class TestBatch:
    def test_compute_all_in_group(self, ohlcv_data):
        results = compute_all_in_group("Volatility Indicators", ohlcv_data)
        assert isinstance(results, dict)
        assert len(results) > 0
        assert "ATR" in results

    def test_compute_all_in_group_invalid(self, ohlcv_data):
        with pytest.raises(ValueError, match="Unknown group"):
            compute_all_in_group("Not A Real Group", ohlcv_data)

    def test_compute_multiple_indicators(self, ohlcv_data):
        configs = [
            {"name": "SMA", "parameters": {"timeperiod": 10}, "label": "SMA_10"},
            {"name": "RSI", "parameters": {"timeperiod": 14}, "label": "RSI_14"},
        ]
        results = compute_multiple_indicators(configs, ohlcv_data)
        assert "SMA_10" in results
        assert "RSI_14" in results
        assert isinstance(results["SMA_10"], np.ndarray)


class TestIntrospection:
    def test_describe_function(self):
        desc = describe_function("BBANDS")
        assert "BBANDS" in desc
        assert "Bollinger Bands" in desc
        assert "Overlap Studies" in desc
        assert "timeperiod" in desc

    def test_list_parameters(self):
        params = list_parameters("STOCH")
        assert "fastk_period" in params
        assert "slowk_period" in params
        assert params["fastk_period"] == 5

    def test_list_input_requirements(self):
        reqs = list_input_requirements("STOCH")
        assert "prices" in reqs
        assert "high" in reqs["prices"]
        assert "low" in reqs["prices"]
        assert "close" in reqs["prices"]

    def test_list_input_requirements_single(self):
        reqs = list_input_requirements("SMA")
        assert "price" in reqs
        assert reqs["price"] == "close"
