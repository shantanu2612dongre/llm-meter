import threading

MODEL_PRICING = {
    "gpt-4": {"input": 0.03 / 1000, "output": 0.06 / 1000},
    "gpt-3.5-turbo": {"input": 0.0015 / 1000, "output": 0.002 / 1000},
}

_pricing_lock = threading.Lock()


def register_model(model_name: str, input_cost: float, output_cost: float):
    with _pricing_lock:
        MODEL_PRICING[model_name] = {
            "input": input_cost,
            "output": output_cost,
        }


def calculate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    with _pricing_lock:
        pricing = MODEL_PRICING.get(model)

    if not pricing:
        return 0.0

    return (
        prompt_tokens * pricing["input"]
        + completion_tokens * pricing["output"]
    )