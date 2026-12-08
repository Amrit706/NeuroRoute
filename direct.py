def run_direct(prompt):
    command, separator, text = prompt.partition(":")
    if separator == ":" and command.strip().lower() == "uppercase":
        return text.strip().upper()
    else:
        return None

if __name__ == "__main__":
    print(run_direct("Uppercase: hello Amrit"))
    print(run_direct("When does boarding close?"))