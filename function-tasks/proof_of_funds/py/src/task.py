import json

def proof_of_fund(input_string):
    """Return whether the response contains more than 1,000 whole tokens."""
    if (
        not isinstance(input_string, dict)
        or input_string.get("status") != "1"
        or input_string.get("message") != "OK"
    ):
        return False

    raw_balance = input_string.get("result")
    if not isinstance(raw_balance, str) or not raw_balance.isdigit():
        return False

    decimals = 18
    minimum_balance = 1000 * (10 ** decimals)
    return int(raw_balance) > minimum_balance


def run_task(input_string):
    """Return the proof-of-funds result for an Etherscan response."""
    return proof_of_fund(input_string)


def main():
    """Read, process, and evaluate a proof-of-funds response."""
    try:
        with open("input.txt", "r") as file:
            input_string = file.read().strip()
    except FileNotFoundError:
        print("Error: The file 'input.txt' does not exist.")
        return
    except Exception as e:
        print(f"An error occurred while reading 'input.txt': {e}")
        return

    try:
        output_string = str(run_task(json.loads(input_string)))
    except Exception as e:
        print(f"An error occurred while processing the input: {e}")
        return

    try:
        with open("output.txt", "w") as file:
            file.write(output_string)
    except Exception as e:
        print(f"An error occurred while writing to 'output.txt': {e}")

if __name__ == "__main__":
    main()
