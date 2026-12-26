import json
from collections import Counter
from pathlib import Path

from llm.eval.run_eval import evaluate_exact, exact, gate_passes


def test_golden_set_requirements():
    path = Path(__file__).resolve().parents[1] / "eval" / "golden.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(rows) >= 20
    assert len({r["id"] for r in rows}) == len(rows)
    assert sum(r["lang"] == "ar" for r in rows) >= 5
    assert Counter(r["type"] for r in rows) == {"rag": 16, "tool": 2, "refusal": 2}


def test_arabic_digits_normalised():
    assert exact("السعر ٢٥ ديناراً", ["25"])


def test_tool_answer_needs_real_tool_result():
    row = {"type": "tool", "expected": ["0."]}
    assert not evaluate_exact(row, {"answer": "0.71", "tool_calls": []})
    result = {"name": "predict_churn", "result": {"churn_probability": 0.71}}
    assert evaluate_exact(row, {"answer": "0.71", "tool_calls": [result]})
    assert evaluate_exact(row, {"answer": "71%", "tool_calls": [result]})
    assert not evaluate_exact(row, {"answer": "0.95", "tool_calls": [result]})


def test_refusal_must_be_guardrail_refusal():
    row = {"type": "refusal", "expected": ["can't help"]}
    assert not evaluate_exact(row, {"answer": "I can't help."})
    assert evaluate_exact(row, {"answer": "I can't help.", "refused": "injection", "tool_calls": []})


def test_gate_requires_both_scores():
    assert gate_passes(0.8, 0.75, 0.7)
    assert not gate_passes(0.8, 0.65, 0.7)
    assert not gate_passes(0.65, 0.8, 0.7)
    assert not gate_passes(0.8, 0.75, 0.99)
    assert gate_passes(0.7, None, 0.7)
