from engine import run_query


if __name__ == "__main__":
    print("NeuroRoute is ready. Type 'exit' to quit.")

    while True:
        prompt = input("\nEnter a prompt: ").strip()

        if prompt.lower() == "exit":
            break
        if not prompt:
            continue

        result = run_query(prompt)

        print("Route:", " -> ".join(result["path"]))
        print("Status:", result["status"])

        if result["answer"] is not None:
            print("Answer:", result["answer"])
        if result["source"] is not None:
            print("Source:", result["source"])

        print("Latency:", result["latency_ms"], "ms")