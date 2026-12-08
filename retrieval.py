import json
import re
from pathlib import Path

HANDBOOK_PATH = Path(__file__).parent / "data" / "handbook.json"
HANDBOOK = json.loads(HANDBOOK_PATH.read_text(encoding="utf-8"))


def normalize(question):
    words = re.findall(r"\w+", question.casefold())
    text = " ".join(words)
    return text.removeprefix("according to the handbook ").removeprefix("handbook ")


STOP_WORDS = {
    "a", "an", "the", "is", "are", "do", "does", "what", "when",
    "how", "much", "can", "i", "my", "to", "of", "please",
}

MIN_SCORE = 0.60
MIN_LEAD = 0.15


def keywords(question):
    return set(normalize(question).split()) - STOP_WORDS


def similarity(query_words, example_words):
    shared = query_words & example_words
    if len(shared) < 2:
        return 0.0

    return len(shared) / len(query_words | example_words)


def run_retrieval(prompt):
    question = normalize(prompt)
    query_words = keywords(prompt)
    ranked = []

    for entry in HANDBOOK:
        best_score = 0.0

        for example in entry["questions"]:
            if question == normalize(example):
                return entry["answer"], entry["id"]

            score = similarity(query_words, keywords(example))
            best_score = max(best_score, score)

        ranked.append((best_score, entry))

    if not ranked:
        return None

    ranked.sort(key=lambda item: item[0], reverse=True)
    best_score, best_entry = ranked[0]
    runner_up = ranked[1][0] if len(ranked) > 1 else 0.0

    if best_score < MIN_SCORE or best_score - runner_up < MIN_LEAD:
        return None

    return best_entry["answer"], best_entry["id"]