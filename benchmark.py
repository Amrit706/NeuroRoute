"""Paired benchmark. Offline is the default; --live requests both Groq model lanes."""
import argparse
import csv
import json
import os
import re
import time
from pathlib import Path
from statistics import mean, median

from arithmetic import run_expression_tool
from calculator import run_calculator
from engine import numbers, run_query
from provider import EXPERT_MODEL, ProviderError, complete
from retrieval import HANDBOOK

ROOT = Path(__file__).resolve().parent


def fixed(prompt):
    # Give the baseline the same handbook and arithmetic tool as the routed app.
    instruction = (
        "Answer the request. Return a JSON object with answer and source. "
        "Use null for both if unanswerable. For uppercase requests use the text after the colon. "
        "For calculations use the supplied calculator result, or null if invalid. "
        "For handbook questions return the exact relevant handbook answer and its id as source. "
        "For summaries write one sentence preserving all figures. Otherwise source is null."
    )
    context = {"request": prompt, "handbook": HANDBOOK}
    if prompt.lower().startswith("calculate"):
        context["calculator_result"] = run_calculator(prompt)
        if context["calculator_result"] is None:
            context["calculator_result"] = run_expression_tool(prompt)
    text, usage = complete(json.dumps(context), instruction, EXPERT_MODEL)
    try:
        body = json.loads(re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text))
        answer, source = body["answer"], body["source"]
    except (KeyError, TypeError, ValueError):
        return None, None, [usage], "invalid_output"
    return answer, source, [usage], "unresolved" if answer is None else "generated"


def score(case, answer, source, status):
    if status in ("provider_error", "invalid_output"):
        return False
    if "facts" in case:
        # Mechanical fact-preservation proxy. Review summaries manually for meaning.
        return isinstance(answer, str) and numbers(answer) == set(case["facts"]) and source is None
    expected = case["answer"]
    if isinstance(expected, (int, float)):
        try:
            return float(answer) == expected and source is None
        except (TypeError, ValueError):
            return False
    return answer == expected and source == case["source"]


def measure(case, lane, live, prices):
    start = time.perf_counter()
    try:
        if lane == "routed":
            result = run_query(case["prompt"], live=live)
            answer, source, trace, status = (result[k] for k in ("answer", "source", "trace", "status"))
            path = " > ".join(result["path"])
        else:
            answer, source, trace, status = fixed(case["prompt"])
            path = EXPERT_MODEL
    except ProviderError as exc:
        answer, source, trace, status, path = None, None, [{"usage_unknown": True}], "provider_error", str(exc)
    ms = (time.perf_counter() - start) * 1000
    unknown = any(s.get("usage_unknown") for s in trace)
    calls = [s for s in trace if "model" in s]
    inp = sum(s.get("input_tokens", 0) for s in calls)
    out = sum(s.get("output_tokens", 0) for s in calls)
    cost = None
    if not unknown and all(s["model"] in prices for s in calls):
        cost = sum((prices[s["model"]][0]*s["input_tokens"] + prices[s["model"]][1]*s["output_tokens"])
                   / 1_000_000 for s in calls)
    return {"group": case["group"], "prompt": case["prompt"], "lane": lane, "path": path,
            "status": status, "answer": answer, "source": source, "passed": score(case, answer, source, status),
            "latency_ms": round(ms, 3), "input_tokens": None if unknown else inp,
            "output_tokens": None if unknown else out, "estimated_usd": cost}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--pause", type=float, default=3, help="seconds between live requests")
    args = parser.parse_args()
    if args.live and not os.environ.get("GROQ_API_KEY"):
        parser.error("Set GROQ_API_KEY in this terminal for the paired benchmark.")
    prices = json.loads(os.getenv("NEUROROUTE_PRICES", "{}"))
    rows = []
    cases = json.loads((ROOT / "data/benchmark.json").read_text(encoding="utf-8"))
    mode = "paired" if args.live else "offline"
    directory = ROOT / "reports"
    directory.mkdir(exist_ok=True)
    for i, case in enumerate(cases):
        lanes = (["routed","fixed"] if i % 2 == 0 else ["fixed","routed"]) if args.live else ["routed"]
        for lane in lanes:
            row = measure(case, lane, args.live, prices)
            rows.append(row)
            print(f"{i+1:02}/{len(cases)} {lane:6} {row['status']:15} {row['latency_ms']} ms", flush=True)
            if args.live:
                time.sleep(max(0, args.pause))
    with (directory / f"{mode}.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for lane in dict.fromkeys(r["lane"] for r in rows):
        items = [r for r in rows if r["lane"] == lane]
        known = all(r["input_tokens"] is not None for r in items)
        summary[lane] = {"passed": sum(r["passed"] for r in items), "cases": len(items),
                         "errors": sum(r["status"] in ("invalid_output","provider_error") for r in items),
                         "mean_ms": round(mean(r["latency_ms"] for r in items), 3),
                         "median_ms": round(median(r["latency_ms"] for r in items), 3),
                         "tokens": sum(r["input_tokens"] + r["output_tokens"] for r in items) if known else None,
                         "estimated_usd": sum(r["estimated_usd"] for r in items)
                            if all(r["estimated_usd"] is not None for r in items) else None}
    print(json.dumps(summary, indent=2))
    (directory / f"{mode}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if args.live and not any(v["errors"] for v in summary.values()):
        (ROOT / "web/benchmark-results.json").write_text(json.dumps(summary), encoding="utf-8")


if __name__ == "__main__":
    main()
