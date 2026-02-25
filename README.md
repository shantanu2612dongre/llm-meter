# llm-meter

A lightweight, provider-agnostic Python SDK for monitoring LLM usage and costs in real-time.

[![PyPI version](https://img.shields.io/pypi/v/llm_meter.svg)](https://pypi.org/project/llm_meter/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- 🚀 **Provider Agnostic**: Works with OpenAI, Anthropic, or any custom model.
- 💰 **Real-time Cost Tracking**: Calculates costs based on token usage.
- 🛡️ **Budget Guardrails**: Set spending limits and receive alerts or trigger stops.
- 📊 **Usage Summaries**: Automatic reporting of token counts and costs by model.
- 🧵 **Thread Safe**: Safe to use in multi-threaded applications.

## Installation

```bash
pip install llm_meter
```

## Quick Start

```python
from llm_meter import UsageMonitor

# Initialize the monitor
monitor = UsageMonitor()

# Track usage for a request
monitor.track(
    model="gpt-4",
    prompt_tokens=100,
    completion_tokens=200
)

# Usage summary will be printed automatically on exit
```

## Advanced Usage

### Budget Limits

Set a spending limit and define what happens when it's reached.

```python
from llm_meter import UsageMonitor, SpendingLimitExceeded

def on_limit_reached(monitor):
    print(f"⚠️ Warning: Spending limit reached! Total spent: ${monitor.total_spent}")

monitor = UsageMonitor(
    spending_limit=5.00,  # $5.00 limit
    on_limit_reached=on_limit_reached,
    raise_on_limit=True    # Raise exception when limit is hit
)

try:
    monitor.track("gpt-4", 50000, 100000)
except SpendingLimitExceeded:
    print("Action blocked due to budget.")
```

### Custom Pricing

Register custom models or override default pricing.

```python
from llm_meter import UsageMonitor, register_model

# Register a custom model: $0.01 per 1k input tokens, $0.02 per 1k output tokens
register_model("my-custom-model", 0.01/1000, 0.02/1000)

monitor = UsageMonitor()
monitor.track("my-custom-model", 500, 500)
```

## Supported Models (Defaults)

- `gpt-4`
- `gpt-3.5-turbo`

*More coming soon! You can add any model manually using `register_model`.*

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

# llm-meter
A lightweight, provider-agnostic Python SDK for monitoring LLM usage and costs in real-time.
