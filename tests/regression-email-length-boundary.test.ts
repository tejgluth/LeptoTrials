import assert from 'node:assert/strict'
import test from 'node:test'
import { normalizeContactEmail } from '../src/utils/trialOutreachEmail'

test('a 254 character address is accepted while 255 is rejected', () => {
  const local = 'a'.repeat(64)
  const domain254 = `${'b'.repeat(63)}.${'c'.repeat(63)}.${'d'.repeat(57)}.com`
  const valid = `${local}@${domain254}`
  const tooLong = `${local}@${domain254.replace(/d{57}/, 'd'.repeat(58))}`
  assert.equal(valid.length, 254)
  assert.equal(normalizeContactEmail(valid), valid)
  assert.equal(tooLong.length, 255)
  assert.equal(normalizeContactEmail(tooLong), undefined)
})
