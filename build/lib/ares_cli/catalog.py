"""Model catalog: which models ares offers per use case, and their default ports.

Add a new use case (e.g. "chat") by adding a new top-level key here — nothing
else in the codebase needs to change for it to show up in `ares init`.

"min_ram" is the total system RAM (GB) below which we won't recommend a model.
"""

CATALOG = {
    "autocomplete": [
        {"id": "qwen25-coder-0.5b-4bit", "repo": "mlx-community/Qwen2.5-Coder-0.5B-Instruct-4bit",
         "label": "Qwen2.5-Coder 0.5B (4-bit)", "ram_gb": 0.6, "min_ram": 8},
        {"id": "qwen25-coder-1.5b-4bit", "repo": "mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit",
         "label": "Qwen2.5-Coder 1.5B (4-bit)  [recommended]", "ram_gb": 1.2, "min_ram": 16},
        {"id": "qwen25-coder-1.5b-8bit", "repo": "mlx-community/Qwen2.5-Coder-1.5B-Instruct-8bit",
         "label": "Qwen2.5-Coder 1.5B (8-bit, higher quality)", "ram_gb": 2.2, "min_ram": 16},
    ],
    "codegen": [
        {"id": "qwen3-coder-14b-4bit", "repo": "mlx-community/Qwen3-Coder-14B-Instruct-4bit",
         "label": "Qwen3-Coder 14B (4-bit) — lighter, faster", "ram_gb": 8.5, "min_ram": 16},
        {"id": "qwen3-coder-30ba3b-4bit", "repo": "mlx-community/Qwen3-Coder-30B-A3B-Instruct-4bit",
         "label": "Qwen3-Coder 30B-A3B MoE (4-bit)  [recommended for 32GB]", "ram_gb": 18.0, "min_ram": 32},
        {"id": "qwen36-27b-4bit", "repo": "mlx-community/Qwen3.6-27B-Instruct-4bit",
         "label": "Qwen3.6 27B dense (4-bit) — higher per-token quality, slower", "ram_gb": 16.0, "min_ram": 32},
    ],
}

ROLE_PORTS = {"autocomplete": 8081, "codegen": 8080}
