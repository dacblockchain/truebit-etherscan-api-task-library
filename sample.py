from dotenv import load_dotenv
from truebit_client import TruebitClient
import os

load_dotenv()

TRUEBIT_API_KEY = os.getenv("TRUEBIT_API_KEY")  # Load API key from
TRUEBIT_NAMESPACE = os.getenv("TRUEBIT_NAMESPACE")  # Load Truebit Namespace
ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")  # Load Etherscan API key

client = TruebitClient(
  base_url="https://run.truebit.network",
  api_key=TRUEBIT_API_KEY
)

data = {
  'namespace': TRUEBIT_NAMESPACE,
  'taskName': 'etherscan-accounts',
  'input': {
      'path': '/api?chainid={chainid}&module={module}&action={action}&address={address}&tag={tag}&apikey={apiKey}',
      'method': 'GET', 'params': {
        'chainid': 1,
        'module': 'account',
        'action': 'balance',
        'address': '0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045',
        'tag': 'latest',
        'apiKey': ETHERSCAN_API_KEY
      }
  },
  'executionTimeout': 10000,
  'async': False
}

# Execute task
response = client.api_task_execute(data)

# Get etherscan response
etherscan_response = response['clearTextSolution']['output']

# Get Execution ID
execution_id = response['executionId']
# Get transcript
transcript = client.get_transcript_by_execution_id(execution_id)

# Get transcript hash
transcript_hash = client.get_transcript_hash(transcript)

# Find transcript by hash
if transcript_hash is None:
    raise RuntimeError("The transcript does not contain a completion hash")
transcript_verified = client.find_transcript_by_hash(transcript_hash)

# Get the hash from the verified transcript
transcript_hash_verified = client.get_transcript_hash(transcript_verified)

# Verify the lookup result and both completion hashes
assert transcript == transcript_verified
assert transcript_hash == transcript_hash_verified
invoice = client.find_invoice_by_execution_id(execution_id)
