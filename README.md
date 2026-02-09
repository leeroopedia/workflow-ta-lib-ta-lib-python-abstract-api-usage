# TA-Lib Abstract API Usage

> Compute technical analysis indicators programmatically using TA-Lib's object-oriented Abstract API with dict/DataFrame inputs and function introspection.

## Overview

### What is this?

This workflow demonstrates how to use TA-Lib's **Abstract API** — an alternative to calling indicator functions directly (like `talib.SMA(close)`). Instead, you create `Function` objects by name (e.g., `Function('SMA')`), pass OHLCV data as dictionaries or pandas DataFrames, and compute indicators with full parameter introspection and dynamic discovery.

### Why use this?

The direct Function API requires you to know exactly which function to call and which arrays to pass. The Abstract API solves this by providing a uniform interface where every indicator works the same way:

- **Dynamic discovery**: iterate over indicator names at runtime instead of hard-coding function calls
- **Introspection**: query any indicator for its parameters, required inputs, output names, and metadata
- **Flexible input**: pass a dict of arrays or a DataFrame — the API auto-selects the correct columns
- **Stateful objects**: set parameters once, then recompute with different data without reconfiguring

### When to use this?

Use the Abstract API when you need to treat indicators generically — for example:

- Building indicator screening tools that iterate over many indicators
- Strategy frameworks that configure indicators from config files
- Parameter optimization loops that test different settings programmatically
- Dashboards that compute all indicators in a group for display

**Example use cases:**
- Compute all 30+ Momentum Indicators on a stock with one loop
- Build a config-driven system where users specify indicators by name
- Introspect function metadata to auto-generate documentation or UIs

---

## Quick Start

### Prerequisites

- Python 3.9+
- TA-Lib C library installed ([installation guide](https://github.com/TA-Lib/ta-lib-python#dependencies))
- numpy, pandas

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-ta-lib-ta-lib-python-abstract-api-usage.git
cd workflow-ta-lib-ta-lib-python-abstract-api-usage
pip install -r requirements.txt
```

**Note:** The `TA-Lib` Python package requires the TA-Lib C library to be installed on your system. See [ta-lib-python installation](https://github.com/TA-Lib/ta-lib-python#install-ta-lib) for platform-specific instructions. On many platforms, `pip install TA-Lib` will install a pre-built binary wheel that includes the C library.

### Basic Usage

```bash
# Run the full 5-step workflow
python scripts/run_workflow.py

# Explore available indicators
python scripts/explore_functions.py --list-groups
python scripts/explore_functions.py --describe BBANDS

# Batch-compute indicators
python scripts/batch_compute.py --group "Momentum Indicators"
```

---

## Project Structure

```
workflow-ta-lib-ta-lib-python-abstract-api-usage/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default indicator configurations
├── src/
│   ├── __init__.py
│   ├── abstract_api/
│   │   ├── __init__.py           # Public API exports
│   │   ├── function_wrapper.py   # Core: create, compute, introspect functions
│   │   ├── batch.py              # Batch computation across groups/configs
│   │   └── introspection.py      # Human-readable function descriptions
│   └── data/
│       ├── __init__.py
│       └── sample_data.py        # Synthetic OHLCV data generation
├── scripts/
│   ├── run_workflow.py           # Full 5-step workflow entry point
│   ├── explore_functions.py      # CLI for function discovery/introspection
│   └── batch_compute.py          # CLI for batch indicator computation
├── examples/
│   ├── 01_basic_usage.py         # Simplest Abstract API patterns
│   ├── 02_dataframe_usage.py     # DataFrame input/output
│   ├── 03_batch_iteration.py     # Iterating over groups and functions
│   └── 04_stateful_recomputation.py  # Parameter persistence and reuse
└── tests/
    └── test_abstract_api.py      # Tests for wrapper, batch, introspection
```

**Why this structure?** This is a tutorial/workflow repository organized by concern:
- `src/abstract_api/` contains reusable wrapper code around TA-Lib's Abstract API
- `src/data/` handles sample data generation so examples run without external files
- `scripts/` provides CLI entry points for running the workflow end-to-end
- `examples/` contains standalone scripts focused on one concept each

---

## Configuration

The `config/default.yaml` file defines indicators for batch computation:

```yaml
indicators:
  - name: SMA
    parameters:
      timeperiod: 20
    label: SMA_20
  - name: RSI
    parameters:
      timeperiod: 14
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data.length` | Number of OHLCV bars to generate | `200` |
| `data.start_price` | Initial price for synthetic data | `100.0` |
| `data.seed` | Random seed for reproducibility | `42` |
| `indicators[].name` | TA-Lib indicator name (case-insensitive) | — |
| `indicators[].parameters` | Parameter overrides for the indicator | `{}` |
| `indicators[].label` | Custom label for the result | indicator name |
| `groups[]` | Function group names for group batch mode | — |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows 5 steps, demonstrated in `scripts/run_workflow.py`:

**Step 1: Prepare Input Data**

```python
# As a dict of numpy arrays
data = {
    'open': np.array([...], dtype=float),
    'high': np.array([...], dtype=float),
    'low': np.array([...], dtype=float),
    'close': np.array([...], dtype=float),
    'volume': np.array([...], dtype=float),
}

# Or as a pandas DataFrame
import pandas as pd
df = pd.DataFrame(data, index=pd.date_range('2024-01-01', periods=200, freq='B'))
```

**Step 2: Instantiate Function Objects**

```python
from talib.abstract import Function

# By name (case-insensitive)
sma = Function('sma')

# Pre-instantiated module globals
from talib.abstract import RSI, BBANDS

# With initial parameters
bbands = Function('BBANDS', timeperiod=20, nbdevup=2, nbdevdn=2)
```

**Step 3: Configure Parameters and Assign Inputs**

```python
# Assign inputs
sma.set_input_arrays(data)

# Set parameters via property
sma.parameters = {'timeperiod': 20}

# Or pass everything in one call (Step 4)
```

**Step 4: Execute and Retrieve Results**

```python
# Call the function object
result = sma()                           # uses stored inputs + parameters
result = sma(data, timeperiod=30)        # override per-call
result = sma.run(new_data)               # run with new data

# Multi-output indicators
upper, middle, lower = bbands(data)

# DataFrame output via .outputs property
sma.set_input_arrays(df)
outputs = sma.outputs  # returns pandas Series
```

**Step 5: Iterate Across Multiple Indicators**

```python
import talib

# Discover all functions
all_funcs = talib.get_functions()           # ['AD', 'ADD', 'ADX', ...]
groups = talib.get_function_groups()        # {'Momentum Indicators': [...], ...}

# Compute all indicators in a group
for name in groups['Momentum Indicators']:
    result = Function(name)(data)
```

### Advanced Options

```bash
# Run workflow with DataFrame input and 500 bars
python scripts/run_workflow.py --length 500 --format dataframe

# Batch compute from config file
python scripts/batch_compute.py --config config/default.yaml

# Compute all groups
python scripts/batch_compute.py --all-groups

# Search for indicators by name
python scripts/explore_functions.py --search EMA

# Get detailed info for a specific indicator
python scripts/explore_functions.py --describe STOCH
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses type hints throughout. Format with:

```bash
pip install black
black src/ scripts/ tests/
```

---

## References

- [TA-Lib Python (ta-lib-python)](https://github.com/TA-Lib/ta-lib-python) — Source repository
- [Abstract API documentation](https://github.com/TA-Lib/ta-lib-python/blob/master/docs/abstract.md) — Official Abstract API guide
- [TA-Lib](https://ta-lib.org) — TA-Lib C library documentation

---

## License

This workflow example is provided under the MIT License. TA-Lib itself is licensed under its own terms — see the [TA-Lib license](https://github.com/TA-Lib/ta-lib-python/blob/master/LICENSE).
