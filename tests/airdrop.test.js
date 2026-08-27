const assert = require('assert');
const { calculateNewBalance } = require('../airdrop');

const rawBalance = 123456789012345678901n;
assert.strictEqual(
  calculateNewBalance(rawBalance, true),
  (rawBalance * 2n) / (10n ** 18n)
);
assert.strictEqual(calculateNewBalance(rawBalance, false), rawBalance);

console.log('Airdrop arithmetic regression tests passed.');
