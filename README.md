# ContextMux: KV-Cache-Aware Token Multiplexer

[![CI](https://github.com/subratsahu3/context-mux/actions/workflows/ci.yml/badge.svg)](https://github.com/subratsahu3/context-mux/actions/workflows/ci.yml)

**Live Interactive Web App:** [https://subratsahu3.github.io/context-mux/](https://subratsahu3.github.io/context-mux/)


High-performance Radix-Trie request router for LLM inference clusters (vLLM, TensorRT-LLM, HuggingFace TGI).

## Architecture
ContextMux inspects incoming token prefixes and routes requests to cluster nodes holding the highest KV-cache prefix overlap, scaling cluster throughput while preventing worker starvation.

## Features
- **Radix-Trie Prefix Indexing:** $O(k)$ prefix lookup for fast dispatch.
- **Adaptive Load Penalty:** Prevents single-worker cache thrashing and hot-spotting.
- **Zero Third-Party Dependencies:** Pure Python standard library implementation.

## Run Tests
```bash
python -m unittest discover -s tests -p "test_*.py"
```

## Author
Subrat Sahu (@subratsahu3) — subratsahu195@gmail.com
