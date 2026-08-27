const BASE_URL = 'https://run.truebit.network';
const QDT_ERC20_ADDRESS = '0xf65B5C5104c4faFD4b709d9D60a185eAE063276c';
const DEPLOY_BLOCK = 12218196;
const RATIO = 2;
const TOKEN_DECIMALS = 18n;

function calculateNewBalance(balance, hasTransactions) {
  return hasTransactions
    ? (balance * BigInt(RATIO)) / (10n ** TOKEN_DECIMALS)
    : balance;
}

function nowTimestamp() {
  return Math.floor(Date.now() / 1000);
}

async function runAirdrop(addressList) {
  const { TruebitClient } = require('./TruebitClient');
  const truebitApiKey = process.env.TRUEBIT_API_KEY;
  const truebitNamespace = process.env.TRUEBIT_NAMESPACE;
  const etherscanApiKey = process.env.ETHERSCAN_API_KEY;

  for (const address of addressList) {
    const client = new TruebitClient({ baseUrl: BASE_URL, apiKey: truebitApiKey });
    let newBalance;
    // Task 1: Get token balance
    const inputDataTask1 = {
      namespace: truebitNamespace,
      taskName: 'etherscan-tokens',
      input: {
        path: '/api?chainid={chainid}&module={module}&action={action}&contractaddress={contractaddress}&address={address}&apikey={apiKey}',
        method: 'GET',
        params: {
          chainid: 1,
          module: 'account',
          action: 'tokenbalance',
          address,
          contractaddress: QDT_ERC20_ADDRESS,
          apiKey: etherscanApiKey,
        },
      },
      executionTimeout: 10000,
      async: false,
    };
    const response1 = await client.apiTaskExecute(inputDataTask1);
    const rawBalance = response1.clearTextSolution.output.result;
    if (!/^\d+$/.test(String(rawBalance))) {
      console.error(`Invalid balance for address ${address}:`, rawBalance);
      continue;
    }
    const balance = BigInt(rawBalance);
    console.log(`Raw balance for ${address}:`, balance.toString());
    // Task 2: Proof of fund
    const inputDataTask2 = {
      namespace: truebitNamespace,
      taskName: 'proof-of-fund-1000',
      input: JSON.stringify(response1.clearTextSolution.output),
      executionTimeout: 6000,
      totalSolutions: 1,
      requiredSolutions: 1,
      taskRequesterTimestamp: nowTimestamp(),
      async: false,
    };
    const response2 = await client.functionTaskExecute(inputDataTask2);
    if (response2.clearTextSolution.output) {
      // Task 3: Get token transactions
      const inputDataTask3 = {
        namespace: truebitNamespace,
        taskName: 'etherscan-accounts',
        input: {
          path: '/api?chainid={chainid}&module={module}&action={action}&address={address}&contractaddress={contractAddress}&startblock={startBlock}&endblock={endBlock}&page={page}&offset={offset}&sort={sort}&apikey={apiKey}',
          method: 'GET',
          params: {
            chainid: 1,
            module: 'account',
            action: 'tokentx',
            address,
            contractAddress: QDT_ERC20_ADDRESS,
            startBlock: DEPLOY_BLOCK,
            endBlock: 99999999,
            page: 1,
            offset: 100,
            sort: 'desc',
            apiKey: etherscanApiKey,
          },
        },
        executionTimeout: 10000,
        async: false,
      };
      const response3 = await client.apiTaskExecute(inputDataTask3);
      newBalance = calculateNewBalance(
        balance,
        Boolean(response3.clearTextSolution.output)
      );
    } else {
      newBalance = balance;
    }
    console.log(`Airdrop Amount NEW TOKEN for ${address}: ${newBalance}`);
  }
}

function main() {
  require('dotenv').config();
  const yargs = require('yargs/yargs');
  const { hideBin } = require('yargs/helpers');
  const argv = yargs(hideBin(process.argv))
    .option('address-list', {
      type: 'string',
      array: true,
      description: 'List of addresses (space-separated)',
      demandOption: true,
    })
    .help()
    .argv;

  return runAirdrop(argv['address-list'].map(String));
}

if (require.main === module) {
  main().catch((error) => {
    console.error('Airdrop failed:', error);
    process.exitCode = 1;
  });
}

module.exports = { calculateNewBalance, runAirdrop };