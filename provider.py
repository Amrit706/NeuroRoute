import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MODEL = "openai/gpt-oss-20b"
EXPERT_MODEL = "openai/gpt-oss-120b"
URL = "https://api.groq.com/openai/v1/chat/completions"


class ProviderError(Exception):
    pass


def complete(text, instruction, model=MODEL):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise ProviderError("Live mode needs a server-side GROQ_API_KEY.")
    payload = {"model": model, "temperature": 0, "max_completion_tokens": 1024,
               "messages": [{"role": "system", "content": instruction},
                            {"role": "user", "content": text}]}
    request = Request(URL, data=json.dumps(payload).encode(), headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json",
        "User-Agent": "NeuroRoute/1.0",
    })
    try:
        with urlopen(request, timeout=35) as response:
            data = json.load(response)
        choice = data["choices"][0]
        answer = (choice["message"]["content"] or "").strip()
        if choice["finish_reason"] != "stop" or not answer:
            raise ProviderError("Model returned an incomplete answer.")
        usage = data["usage"]
        return answer, {"model": data["model"], "input_tokens": usage["prompt_tokens"],
                        "output_tokens": usage["completion_tokens"]}
    except HTTPError as exc:
        raise ProviderError(f"Groq returned HTTP {exc.code}.") from exc
    except (URLError, OSError) as exc:
        raise ProviderError("Could not reach Groq within this request.") from exc
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ProviderError("Groq returned an unreadable response.") from exc


def summarize(text):
    return complete(text, "Summarize the supplied text in one sentence. Preserve important numbers.")
