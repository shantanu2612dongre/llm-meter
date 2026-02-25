import unittest
import threading
from llm_meter import UsageMonitor, SpendingLimitExceeded, register_model

class TestUsageMonitor(unittest.TestCase):
    def setUp(self):
        self.monitor = UsageMonitor(spending_limit=0.1, max_records=5)

    def test_tracking_and_cost(self):
        cost = self.monitor.track("gpt-4", 1000, 1000)
        self.assertEqual(cost, 0.03 + 0.06)
        self.assertEqual(self.monitor.total_spent, cost)
        self.assertEqual(self.monitor.total_calls, 1)

    def test_spending_limit_callback(self):
        called = False
        def callback(m):
            nonlocal called
            called = True
        
        self.monitor.on_limit_reached = callback
        self.monitor.track("gpt-4", 2000, 2000) # 0.09 * 2 = 0.18 > 0.1
        self.assertTrue(called)

    def test_spending_limit_exception(self):
        self.monitor.raise_on_limit = True
        with self.assertRaises(SpendingLimitExceeded):
            self.monitor.track("gpt-4", 2000, 2000)

    def test_max_records(self):
        for _ in range(10):
            self.monitor.track("gpt-4", 10, 10)
        self.assertEqual(len(self.monitor.records), 5)

    def test_thread_safety_stress(self):
        def worker():
            for _ in range(100):
                self.monitor.track("gpt-3.5-turbo", 1000, 1000)
        
        threads = [threading.Thread(target=worker) for _ in range(10)]
        for t in threads: t.start()
        for t in threads: t.join()
        
        # 10 threads * 100 calls = 1000 calls
        self.assertEqual(self.monitor.total_calls, 1000)
        # Check model totals matches total spent
        self.assertAlmostEqual(self.monitor.total_spent, self.monitor.model_totals["gpt-3.5-turbo"])

    def test_register_model_thread_safety(self):
        def worker(i):
            register_model(f"model-{i}", 0.01, 0.02)
        
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(100)]
        for t in threads: t.start()
        for t in threads: t.join()
        
        from llm_meter.pricing import MODEL_PRICING
        self.assertIn("model-99", MODEL_PRICING)

if __name__ == "__main__":
    unittest.main()
