from router import choose_route
from direct import run_direct

if __name__ == "__main__":
    prompt = input("Enter a prompt: ")
    route = choose_route(prompt)
    print("Selected route:", route)

    if route == "direct":
        answer = run_direct(prompt)
        print(answer)