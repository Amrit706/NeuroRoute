from router import choose_route
from direct import run_direct
from calculator import run_calculator

if __name__ == "__main__":
    prompt = input("Enter a prompt: ")
    route = choose_route(prompt)
    print("Selected route:", route)

    if route == "direct":
        answer = run_direct(prompt)
    elif route == "calculator":
        answer = run_calculator(prompt)
    else:
        answer = None

    if answer is None:
        print("This route could not answer the prompt.")
    else:
        print("Answer:", answer)