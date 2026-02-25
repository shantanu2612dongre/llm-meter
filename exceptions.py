class SpendingLimitExceeded(Exception):
    """Exception raised when the configured spending limit is exceeded."""
    def __init__(self, limit: float, total_spent: float):
        self.limit = limit
        self.total_spent = total_spent
        self.message = f"Spending limit of ${limit:.4f} exceeded. Total spent: ${total_spent:.4f}"
        super().__init__(self.message)
