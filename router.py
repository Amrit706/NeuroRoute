import re

SUMMARY = re.compile(r"^\s*(?:please\s+)?(?:summari[sz]e|condense|give me a summary of)\b\s*:?\s*", re.I)


def choose_route(prompt):
    text = prompt.strip().casefold()
    if SUMMARY.match(prompt):
        return "summarize"
    if text.startswith("calculate"):
        return "calculator"
    if "handbook" in text:
        return "retrieval"
    return "direct"
