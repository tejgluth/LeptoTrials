import assert from 'node:assert/strict'
import test from 'node:test'
import { parseAgeToYears } from '../src/utils/ageParser'

test('decimal year ages are parsed instead of rejected', () => {
  assert.equal(parseAgeToYears('0.5 Years'), 0.5)
})
