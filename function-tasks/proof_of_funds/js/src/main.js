const fs = require('fs');

// Return whether the response contains more than 1,000 whole tokens.
function proofOfFund(input) {
    if (
        !input ||
        typeof input !== 'object' ||
        input.status !== '1' ||
        input.message !== 'OK' ||
        typeof input.result !== 'string' ||
        !/^\d+$/.test(input.result)
    ) {
        return false;
    }

    const minimumBalance = 1000n * (10n ** 18n);
    return BigInt(input.result) > minimumBalance;
}

// Process input and return the proof-of-funds result.
function runTask(input) {
    return proofOfFund(input);
}

const data = fs.readFileSync('input.txt', 'utf8');
const output = runTask(JSON.parse(data.trim()));
fs.writeFileSync('output.txt', String(output));
