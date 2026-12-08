from time import perf_counter

from calculator import run_calculator
from direct import run_direct
from retrieval import run_retrieval
from router import choose_route


def run_query(prompt):
    started = perf_counter()
    first_route = choose_route(prompt)
    routes = [first_route, "retrieval"] if first_route == "direct" else [first_route]
    trace = []
    answer = None
    source = None

    for route in routes:
        step_started = perf_counter()

        if route == "direct":
            answer = run_direct(prompt)
            if answer is None:
                outcome, reason = "escalated", "Direct handler could not answer. Trying the handbook."
            else:
                outcome, reason = "accepted", "Applied the requested text transformation."

        elif route == "calculator":
            answer = run_calculator(prompt)
            if answer is None:
                outcome, reason = "unresolved", "The calculator could not evaluate this expression."
            else:
                outcome, reason = "accepted", "The calculator returned a numeric result."

        elif route == "retrieval":
            match = run_retrieval(prompt)
            if match is None:
                outcome, reason = "unresolved", "No handbook entry matched reliably."
            else:
                answer, source = match
                outcome, reason = "accepted", f"Matched handbook entry {source}."

        else:
            raise ValueError(f"Unknown route: {route}")

        trace.append({
            "route": route,
            "outcome": outcome,
            "reason": reason,
            "latency_ms": round((perf_counter() - step_started) * 1000, 3),
        })

        if outcome != "escalated":
            break

    return {
        "path": [step["route"] for step in trace],
        "status": trace[-1]["outcome"],
        "answer": answer,
        "source": source,
        "latency_ms": round((perf_counter() - started) * 1000, 3),
        "trace": trace,
    }