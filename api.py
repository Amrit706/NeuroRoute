import json
import os
from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from engine import events

WEB = Path(__file__).resolve().parent / "web"


async def index(request):
    return FileResponse(WEB / "index.html")


async def health(request):
    return JSONResponse({"status": "ok", "live_available": bool(os.getenv("GROQ_API_KEY"))})


async def query(request):
    try:
        data = await request.json()
    except ValueError:
        return JSONResponse({"error": "Expected a JSON object."}, status_code=400)
    if not isinstance(data, dict):
        return JSONResponse({"error": "Expected a JSON object."}, status_code=400)
    prompt = data.get("prompt")
    live = data.get("live", False)
    if not isinstance(prompt, str) or not 1 <= len(prompt.strip()) <= 4000 or type(live) is not bool:
        return JSONResponse({"error": "Enter 1–4000 characters and a boolean live value."}, status_code=422)
    if prompt.lstrip().lower().startswith("calculate") and len(prompt) > 240:
        return JSONResponse({"error": "Use a shorter calculator expression."}, status_code=422)

    def stream():
        for event in events(prompt.strip(), live=live):
            yield json.dumps(event, allow_nan=False) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


app = Starlette(routes=[
    Route("/", index), Route("/health", health), Route("/api/query", query, methods=["POST"]),
    Mount("/assets", StaticFiles(directory=WEB), name="assets"),
])
