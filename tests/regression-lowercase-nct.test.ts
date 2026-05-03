import assert from 'node:assert/strict'
import test from 'node:test'
import { isNctId } from '../functions/_lib/contactAnalytics'

test('registry IDs accept lowercase input consistently', () => {
  assert.equal(isNctId('nct12345678'), true)
})
