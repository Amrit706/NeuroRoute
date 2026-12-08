from time import perf_counter

from calculator import run_calculator
from direct import run_direct
from retrieval import run_retrieval
from router import choose_route


def run_query(prompt):
    start = perf_counter()
    route = choose_route(prompt)
    path = [route]
    answer = None
    source = None

    if route == "direct":
        answer = run_direct(prompt)

        if answer is None:
            route = "retrieval"
            path.append(route)

    if route == "retrieval":
        match = run_retrieval(prompt)
        if match is not None:
            answer, source = match

    elif route == "calculator":
        answer = run_calculator(prompt)

    return {
        "path": path,
        "status": "accepted" if answer is not None else "unresolved",
        "answer": answer,
        "source": source,
        "latency_ms": round((perf_counter() - start) * 1000, 3),
    }