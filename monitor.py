import threading
import datetime
import atexit
from .pricing import calculate_cost
from .exceptions import SpendingLimitExceeded


class UsageMonitor:
    def __init__(
        self,
        spending_limit: float | None = None,
        on_limit_reached=None,
        raise_on_limit: bool = False,
        auto_report: bool = True,
        max_records: int = 1000,
    ):
        self.spending_limit = spending_limit
        self.on_limit_reached = on_limit_reached
        self.raise_on_limit = raise_on_limit
        self.max_records = max_records

        self.total_spent = 0.0
        self.total_calls = 0
        self.model_totals = {}
        self.records = []

        self._lock = threading.Lock()

        if auto_report:
            atexit.register(self._print_summary)

    def track(
        self,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
    ):
        cost = calculate_cost(model, prompt_tokens, completion_tokens)
        should_trigger_limit = False

        with self._lock:
            self.total_spent += cost
            self.total_calls += 1

            self.model_totals[model] = (
                self.model_totals.get(model, 0.0) + cost
            )

            if len(self.records) < self.max_records:
                self.records.append(
                    {
                        "model": model,
                        "prompt_tokens": prompt_tokens,
                        "completion_tokens": completion_tokens,
                        "cost": cost,
                        "timestamp": datetime.datetime.utcnow().isoformat(),
                    }
                )

            if (
                self.spending_limit is not None
                and self.total_spent > self.spending_limit
            ):
                should_trigger_limit = True
                snapshot_spent = self.total_spent

        if should_trigger_limit:
            if self.on_limit_reached:
                self.on_limit_reached(self)

            if self.raise_on_limit:
                raise SpendingLimitExceeded(
                    self.spending_limit,
                    snapshot_spent,
                )

        return cost

    def reset(self):
        with self._lock:
            self.total_spent = 0.0
            self.total_calls = 0
            self.model_totals.clear()
            self.records.clear()

    def _print_summary(self):
        with self._lock:
            total_spent = self.total_spent
            total_calls = self.total_calls
            model_totals = self.model_totals.copy()
            spending_limit = self.spending_limit

        print("\n====== LLM USAGE SUMMARY ======")
        print(f"Total Spent: ${total_spent:.6f}")
        print(f"Total Calls: {total_calls}")

        if spending_limit is not None:
            remaining = spending_limit - total_spent
            status = "EXCEEDED" if remaining < 0 else "OK"
            print(f"Budget: ${spending_limit:.4f} ({status})")
            print(f"Remaining: ${remaining:.6f}")

        print("\nPer Model:")
        for model, cost in model_totals.items():
            print(f"  {model}: ${cost:.6f}")

        print("===============================\n")