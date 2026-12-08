---
title: NeuroRoute
emoji: 🧭
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
---

# NeuroRoute

A request router for formatting, handbook questions, arithmetic and model-backed summaries.
Run the same engine from the CLI or the streaming website. Short formatting and arithmetic
use local handlers. Handbook results cite the two-entry demo corpus. Summary requests
use Groq's GPT-OSS 20B and retry once on GPT-OSS 120B if the set of numeric literals changes.
A failed second check returns an unresolved result. Lexical retrieval and numeric checks
have limited coverage. Numeric preservation alone cannot establish that a summary is accurate.

## Run on Windows

From the project folder, run `python -m pip install -r requirements.txt`, then
`python -m uvicorn api:app --port 7860`. Open http://127.0.0.1:7860.
Use `python -m unittest discover -v` to run the tests.

## Demo

Enter `Uppercase: NeuroRoute`, then `What time does boarding close?` and
`When does boarding open?`. The last two illustrate a cited fallback and an unresolved request.
For a live summary, set the server environment variable `GROQ_API_KEY`, enable hosted summary
calls on the form and try `Summarize: 80 requests ran locally and 40 ran remotely.`
Live mode sends the summary source text to Groq and consumes the account's quota.

## Benchmark

Run `python benchmark.py` for the offline smoke evaluation and
`python benchmark.py --live` for 30 paired cases. The fixed model is GPT-OSS 120B with
the same handbook and arithmetic result available. Both lanes alternate order across prompts.
Reports contain raw answers, source IDs, quality checks, latency and reported usage. Quality is a
task-specific check. Inspect summary meaning manually. Some cases overlap development examples.
A successful paired run publishes aggregate results at /assets/benchmark.html.
Optional rates in NEUROROUTE_PRICES are USD per million input/output tokens per model as JSON.
Reported costs using those rates are estimates.

## Docker

Build with `docker build -t neuroroute .`. Start with
`docker run --rm -p 127.0.0.1:7860:7860 -e GROQ_API_KEY neuroroute`.
Hugging Face Spaces can build this Dockerfile directly on CPU Basic.
Configure the Groq key as a Space secret to enable live mode. Check /health after deployment.
