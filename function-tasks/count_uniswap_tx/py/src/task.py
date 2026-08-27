import json

def count_uniswap_transaction(input_string):
    """Return whether the response contains more than ten Uniswap transactions."""
    if (
        not isinstance(input_string, dict)
        or input_string.get("status") != "1"
        or input_string.get("message") != "OK"
        or not isinstance(input_string.get("result"), list)
    ):
        return False

    uniswap_transaction = "ethUnoswap"
    count = 0
    for transaction in input_string["result"]:
        function_name = transaction.get("functionName") if isinstance(transaction, dict) else None
        if isinstance(function_name, str) and uniswap_transaction in function_name:
            count += 1
    return count > 10

def run_task(transactions):
    """Count Uniswap transactions and return ``True`` when there are more than ten."""
    return count_uniswap_transaction(transactions)

def main():
    """Read, process, and count Uniswap transactions."""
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
