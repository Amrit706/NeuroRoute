import re
from time import perf_counter

from arithmetic import compound_expression, run_expression_tool
from calculator import run_calculator
from direct import run_direct
from provider import EXPERT_MODEL, MODEL, ProviderError, complete
from retrieval import run_retrieval
from router import SUMMARY, choose_route


def numbers(text):
    return set(re.findall(r"(?<!\w)-?\d+(?:\.\d+)?", text))


def events(prompt, *, live=True):
    started = perf_counter()
    route = choose_route(prompt)
    trace = []
    answer = source = None
    summary_text = SUMMARY.sub("", prompt, count=1).strip()
    while True:
        yield {"event": "start", "route": route}
        tick = perf_counter()
        usage = {}
        next_route = None
        if route == "direct":
            answer = run_direct(prompt)
            if answer is None:
                next_route = "retrieval"
                reason = "Direct handler passed the question to the handbook."
            else:
                reason = "Applied the requested text transformation."
        elif route == "calculator":
            answer = run_calculator(prompt)
            reason = "Computed the expression." if answer is not None else "Expected two integers and a supported operation."
            if answer is None and compound_expression(prompt) is not None:
                next_route = "expression_tool"
                reason = "Expression needs parentheses or multiple operations."
        elif route == "expression_tool":
            answer = run_expression_tool(prompt)
            reason = "Evaluated the expression tree." if answer is not None else "Unsupported or undefined expression."
        elif route == "retrieval":
            match = run_retrieval(prompt)
            if match:
                answer, source = match
                reason = f"Selected handbook entry {source}."
            else:
                reason = "No handbook entry matched reliably."
        else:
            reason = "Add source text after Summarize."
            if summary_text and not live:
                reason = "Select Live to send a summary request to Groq."
            elif summary_text:
                model = EXPERT_MODEL if route == "expert" else MODEL
                instruction = "Summarize the supplied text in one sentence. Preserve every number exactly and introduce no new numbers."
                try:
                    candidate, usage = complete(summary_text, instruction, model)
                    if numbers(candidate) == numbers(summary_text):
                        answer = candidate
                        reason = "Generated a summary. Numeric consistency check passed."
                    elif route == "summarize":
                        reason = "Numbers changed. Retrying once with the expert model."
                        next_route = "expert"
                    else:
                        reason = "Expert summary also failed the numeric check."
                except ProviderError as exc:
                    reason = str(exc)
                    usage = {"model": model, "usage_unknown": True}
        if next_route:
            outcome = "escalated"
        elif usage.get("usage_unknown"):
            outcome = "provider_error"
        elif answer is None:
            outcome = "unresolved"
        elif route in ("expert", "summarize"):
            outcome = "generated"
        else:
            outcome = "accepted"

        step = {"route": route, "outcome": outcome, "reason": reason,
                "latency_ms": round((perf_counter() - tick) * 1000, 3), **usage}
        trace.append(step)
        yield {"event": "step", **step}
        if next_route is None:
            break
        route = next_route
    yield {"event": "result", "path": [s["route"] for s in trace], "trace": trace,
           "status": outcome, "answer": answer, "source": source,
           "latency_ms": round((perf_counter() - started) * 1000, 3)}


def run_query(prompt, *, live=True):
    for event in events(prompt, live=live):
        if event["event"] == "result":
            return event
