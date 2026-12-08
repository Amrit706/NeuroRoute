def choose_route(prompt):
    text = prompt.strip().lower()
    if text.startswith("calculate"):
        return "calculator"
    elif "handbook" in text:
        return "retrieval"
    else:
        return "direct"


if __name__ == "__main__":
    print(choose_route("  Calculate 7 * 16"))
    print(choose_route("Hello Amrit"))
    print(choose_route("According to the HANDBOOK, when does boarding close?"))