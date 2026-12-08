const el = id => document.getElementById(id);
const examples = ["What time does boarding close?", "Uppercase: NeuroRoute", "Calculate 7 - 7",
                  "When does boarding open?", "Summarize: The pilot handled 120 requests. It routed 80 locally and 40 remotely."];
el("example").onchange = () => { el("prompt").value = examples[el("example").selectedIndex]; };
fetch("/health").then(r => r.json()).then(h => {
  el("health").textContent = h.live_available ? "Hosted model available" : "Offline mode available";
  el("live").disabled = !h.live_available;
}).catch(() => { el("health").textContent = "Connection unavailable"; });

function show(event) {
  if (event.event === "start") {
    const node = document.createElement("span");
    node.className = "node active";
    if (el("path").children.length) el("path").append(" → ");
    node.textContent = event.route;
    el("path").append(node);
  } else if (event.event === "step") {
    el("path").lastElementChild.className = "node " +
      (["generated","accepted"].includes(event.outcome) ? "done" : "failed");
    const row = document.createElement("li");
    row.textContent = [event.route, event.outcome, event.reason, event.model, event.latency_ms + " ms"].filter(Boolean).join(" · ");
    el("steps").append(row);
  } else if (event.event === "result") {
    el("answer").textContent = event.answer ?? event.trace.at(-1).reason;
    el("source").textContent = event.source ? "Handbook source · " + event.source : "";
    el("ms").textContent = event.latency_ms + " ms";
    el("tokens").textContent = event.trace.some(s => s.usage_unknown) ? "Unknown" :
      event.trace.reduce((sum,s) => sum + (s.input_tokens ?? 0) + (s.output_tokens ?? 0), 0);
    el("outcome").textContent = event.status;
  }
}

el("request").onsubmit = async e => {
  e.preventDefault();
  el("run").disabled = true;
  for (const id of ["path","answer","source","steps"]) el(id).replaceChildren();
  for (const id of ["ms","tokens","outcome"]) el(id).textContent = "—";
  try {
    const response = await fetch("/api/query", {method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({prompt:el("prompt").value, live:el("live").checked})});
    if (!response.ok) throw new Error((await response.json()).error ?? "Request failed");
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    let finished = false;
    while (true) {
      const part = await reader.read();
      if (part.done) break;
      buffer += part.value;
      const lines = buffer.split("\n");
      buffer = lines.pop();
      for (const line of lines) {
        if (!line) continue;
        const event = JSON.parse(line);
        show(event);
        if (event.event === "result") finished = true;
      }
    }
    if (!finished) throw new Error("The connection closed before the final result.");
  } catch (error) { el("outcome").textContent = "Error"; el("answer").textContent = error.message; }
  finally { el("run").disabled = false; }
};
