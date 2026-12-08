import json
import re
from pathlib import Path

HANDBOOK_PATH = Path(__file__).parent / "data" / "handbook.json"
HANDBOOK = json.loads(HANDBOOK_PATH.read_text(encoding="utf-8"))


def normalize(question):
    words = re.findall(r"\w+", question.casefold())
    return " ".join(words).removeprefix("according to the handbook ")


def run_retrieval(prompt):
    question = normalize(prompt)

    for entry in HANDBOOK:
        for example in entry["questions"]:
            if question == normalize(example):
                return entry["answer"], entry["id"]

    return None