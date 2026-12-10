
"""Run the evaluation set and write scored results to results/evaluation_results.json."""
from pathlib import Path
import json
from assistant import GroundedAssistant

ROOT = Path(__file__).resolve().parent

def main():
    assistant = GroundedAssistant.from_directory(ROOT / "documents")
    cases = json.loads((ROOT / "evaluation" / "test_cases.json").read_text(encoding="utf-8"))
    results = []
    passed = 0

    for case in cases:
        output = assistant.answer(case["question"])
        checks = {
            "expected_status": output["status"] == case["expected_status"],
            "source_requirement": (len(output["sources"]) > 0) if case["expect_source"] else (len(output["sources"]) == 0),
            "expected_phrase": case.get("expected_phrase", "").lower() in output["answer"].lower()
                if case.get("expected_phrase") else True
        }
        score = round(100 * sum(checks.values()) / len(checks), 2)
        passed_case = all(checks.values())
        passed += int(passed_case)
        results.append({
            "id": case["id"],
            "question": case["question"],
            "expected_status": case["expected_status"],
            "actual_status": output["status"],
            "checks": checks,
            "score": score,
            "passed": passed_case,
            "answer": output["answer"],
            "sources": output["sources"]
        })

    summary = {
        "total_cases": len(results),
        "passed_cases": passed,
        "failed_cases": len(results) - passed,
        "overall_score_percent": round(100 * passed / len(results), 2) if results else 0,
        "scoring": "A case passes only when all checks pass; each case score is the percentage of checks passed.",
        "results": results
    }
    out = ROOT / "results" / "evaluation_results.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Evaluation: {passed}/{len(results)} cases passed ({summary['overall_score_percent']}%).")
    print(f"Detailed results saved to: {out.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
