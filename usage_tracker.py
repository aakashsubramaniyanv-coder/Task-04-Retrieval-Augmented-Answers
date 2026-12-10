
"""Transparent usage estimation. This local demo makes no paid model/API calls."""
import re

class UsageTracker:
    def __init__(self, input_cost_per_1k=0.0, output_cost_per_1k=0.0):
        self.input_rate = input_cost_per_1k
        self.output_rate = output_cost_per_1k
        self.records = []

    @staticmethod
    def estimate_tokens(text):
        # Reproducible approximation: roughly one token per 4 characters.
        return max(1, (len(text) + 3) // 4) if text else 0

    def record(self, prompt, response):
        input_tokens = self.estimate_tokens(prompt)
        output_tokens = self.estimate_tokens(response)
        total = input_tokens + output_tokens
        cost = (input_tokens / 1000 * self.input_rate) + (output_tokens / 1000 * self.output_rate)
        record = {
            "input_tokens_estimated": input_tokens,
            "output_tokens_estimated": output_tokens,
            "total_tokens_estimated": total,
            "estimated_cost_usd": round(cost, 8),
            "cost_note": "Local extractive mode; no external LLM/API call was made. Token counts are estimates."
        }
        self.records.append(record)
        return record
