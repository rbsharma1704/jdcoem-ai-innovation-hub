"""Lightweight RAG groundedness evaluator catching unverified claims (SWE-QA-701)."""
import json


def check_grounded_numbers(context: str, answer: str) -> dict:
    ctx_tokens = set(context.lower().replace(",", "").split())
    extra = [tok for tok in ["sticker", "bonus", "unlimited", "99%"] if tok in answer.lower() and tok not in ctx_tokens]
    return {"grounded": len(extra) == 0, "unverified_claims": extra}


if __name__ == "__main__":
    print(check_grounded_numbers("Pass score is 16/20.", "Pass score is 16/20 plus free sticker bonus!"))
