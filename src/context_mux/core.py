"""ContextMux Core Engine: Prefix-Cache-Aware Token Multiplexer."""

from typing import Dict, List, Optional, Set, Tuple


class RadixNode:
    """Represents a token node in the prefix radix trie."""

    def __init__(self):
        self.children: Dict[str, "RadixNode"] = {}
        self.worker_ids: Set[str] = set()


class ContextMuxRouter:
    """
    Routes LLM prompt token sequences to downstream inference workers
    to maximize KV-cache prefix hits while avoiding worker hot-spotting.
    """

    def __init__(self, workers: List[str], load_penalty_weight: float = 0.5):
        if not workers:
            raise ValueError("Worker list cannot be empty.")
        self.workers = list(workers)
        self.load_penalty_weight = load_penalty_weight
        self.root = RadixNode()
        self.worker_loads: Dict[str, int] = {w: 0 for w in self.workers}

    def register_cache(self, worker_id: str, tokens: List[str]) -> None:
        """Indexes cached token sequence for a given inference worker."""
        if worker_id not in self.worker_loads:
            raise KeyError(f"Unknown worker {worker_id}")
        curr = self.root
        for tok in tokens:
            if tok not in curr.children:
                curr.children[tok] = RadixNode()
            curr = curr.children[tok]
            curr.worker_ids.add(worker_id)

    def route(self, tokens: List[str]) -> Tuple[str, int]:
        """
        Determines the optimal worker to process the token sequence.
        Returns: (selected_worker_id, matched_tokens_count)
        """
        curr = self.root
        matched_depth = 0
        candidate_workers: Dict[str, int] = {}

        for tok in tokens:
            if tok in curr.children:
                curr = curr.children[tok]
                matched_depth += 1
                for w in curr.worker_ids:
                    candidate_workers[w] = matched_depth
            else:
                break

        if candidate_workers:
            # Score = matched_tokens - (load_penalty * current_load)
            best_worker = max(
                candidate_workers.keys(),
                key=lambda w: candidate_workers[w] - (self.load_penalty_weight * self.worker_loads[w])
            )
            matched_len = candidate_workers[best_worker]
        else:
            # Cold route: pick worker with lowest inflight load
            best_worker = min(self.workers, key=lambda w: self.worker_loads[w])
            matched_len = 0

        self.worker_loads[best_worker] += 1
        return best_worker, matched_len

    def release(self, worker_id: str) -> None:
        """Decrements inflight worker load when inference finishes."""
        if worker_id in self.worker_loads and self.worker_loads[worker_id] > 0:
            self.worker_loads[worker_id] -= 1
