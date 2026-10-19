'use strict';

// Fixed bounds cannot be disabled by caller options.
const MAX_NESTING = 128;
const guard = (depth, allowance = 0) => {
  if (depth > MAX_NESTING + allowance) {
    throw new SyntaxError(`Brace pattern nesting exceeds maximum depth (${MAX_NESTING})`);
  }
};
module.exports = { MAX_NESTING, guard };
