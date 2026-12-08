from engine import run_query

if __name__ == "__main__":
    print("NeuroRoute is ready. Type 'exit' to quit.")
    while True:
        prompt = input("\nEnter a prompt: ").strip()
        if prompt.lower() == "exit":
            break
        if prompt:
            result = run_query(prompt)
            for step in result["trace"]:
                print(f"{step['route']} -> {step['outcome']} | {step['reason']} | {step['latency_ms']} ms")
            print("Status:", result["status"])
            if result["answer"] is not None:
                print("Answer:", result["answer"])
            if result["source"]:
                print("Source:", result["source"])
