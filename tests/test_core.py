import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from context_mux.core import ContextMuxRouter


class TestContextMuxRouter(unittest.TestCase):
    def setUp(self):
        self.router = ContextMuxRouter(workers=["gpu-1", "gpu-2", "gpu-3"])

    def test_cold_start_routes_to_first_least_loaded(self):
        worker, hit = self.router.route(["<SYS>", "Hello"])
        self.assertEqual(hit, 0)
        self.assertIn(worker, ["gpu-1", "gpu-2", "gpu-3"])
        self.assertEqual(self.router.worker_loads[worker], 1)

    def test_cache_affinity_routing(self):
        system_tokens = ["<SYS>", "Act", "as", "code", "reviewer"]
        self.router.register_cache("gpu-2", system_tokens)

        # Incoming prompt starts with system_tokens
        prompt = ["<SYS>", "Act", "as", "code", "reviewer", "Check", "this", "Python"]
        worker, hit = self.router.route(prompt)
        self.assertEqual(worker, "gpu-2")
        self.assertEqual(hit, 5)

    def test_load_balancing_under_heavy_worker_strain(self):
        system_tokens = ["<SYS>", "Common", "Prompt"]
        self.router.register_cache("gpu-1", system_tokens)
        self.router.worker_loads["gpu-1"] = 100  # Artificially heavily loaded

        worker, hit = self.router.route(system_tokens)
        # Even with cache, huge load penalty shifts to least loaded worker
        self.assertNotEqual(worker, "gpu-1")

    def test_release_load(self):
        worker, _ = self.router.route(["Prompt"])
        initial_load = self.router.worker_loads[worker]
        self.router.release(worker)
        self.assertEqual(self.router.worker_loads[worker], initial_load - 1)


if __name__ == "__main__":
    unittest.main()
