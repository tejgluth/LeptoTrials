import assert from 'node:assert/strict'
import test from 'node:test'
import { isContactAction, isNctId, tokensMatch } from './contactAnalytics'

test('validates the public event schema', () => {
  assert.equal(isContactAction('email_click'), true)
  assert.equal(isContactAction('email_copy'), true)
  assert.equal(isContactAction('view'), false)
  assert.equal(isNctId('NCT12345678'), true)
  assert.equal(isNctId('NCT123'), false)
})

test('tokensMatch accepts only the exact token, including length mismatches', () => {
  assert.equal(tokensMatch('same-token', 'same-token'), true)
  assert.equal(tokensMatch('wrong-token', 'same-token'), false)
  assert.equal(tokensMatch('short', 'much-longer-token'), false)
  assert.equal(tokensMatch('same-token\u0000', 'same-token'), false)
  assert.equal(tokensMatch('', 'same-token'), false)
})
