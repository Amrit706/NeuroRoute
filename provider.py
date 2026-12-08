import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


MODEL = "openai/gpt-oss-20b"
URL = "https://api.groq.com/openai/v1/chat/completions"


class ProviderError(Exception):
    pass


def summarize(text):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise ProviderError("GROQ_API_KEY is missing from this terminal.")

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": "Summarize the supplied text in one sentence. Preserve important numbers.",
            },
            {"role": "user", "content": text},
        ],
        "max_completion_tokens": 1024,
    }

    request = Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "NeuroRoute/0.1",
        },
    )

    try:
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
    except HTTPError as exc:
        raise ProviderError(f"Groq returned HTTP {exc.code}: {exc.reason}") from exc
    except (URLError, TimeoutError) as exc:
        raise ProviderError("Could not reach Groq. Check the connection and try again.") from exc

    choice = data["choices"][0]
    answer = (choice["message"]["content"] or "").strip()
    if choice["finish_reason"] != "stop" or not answer:
        raise ProviderError("Groq did not return a complete summary.")

    usage = {
        "model": data["model"],
        "input_tokens": data["usage"]["prompt_tokens"],
        "output_tokens": data["usage"]["completion_tokens"],
    }
    return answer, usage