const fs = require('fs');

// Function to count Uniswap transactions
function countUniswapTransaction(input) {
    // Validate input object
    if (
        !input ||
        typeof input !== 'object' ||
        input.status !== '1' ||
        input.message !== 'OK' ||
        !Array.isArray(input.result)
    ) {
        return false;
    }

    // Iterate through transactions in the result
    const UNISWAP_TRANSACTION = 'ethUnoswap';
    let count = 0;
    for (const tx of input.result) {
        const functionName = tx && typeof tx.functionName === 'string' ? tx.functionName : '';
        if (functionName.includes(UNISWAP_TRANSACTION)) {
            count += 1;
        }
    }
    return count > 10;
}

// Function to process input and return result
function runTask(input) {
    return countUniswapTransaction(input);
}

const data = fs.readFileSync('input.txt', 'utf8');
const output = runTask(JSON.parse(data.trim()));
fs.writeFileSync('output.txt', String(output));
