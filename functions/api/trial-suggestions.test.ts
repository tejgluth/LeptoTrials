import assert from 'node:assert/strict'
import test from 'node:test'
import { onRequest } from './trial-suggestions'

test('retired suggestion endpoint answers 410 for every method', async () => {
  for (const method of ['GET', 'POST', 'PUT']) {
    const request = new Request('https://leptotrials.com/api/trial-suggestions', { method, body: method === 'GET' ? null : '{"name":"x"}' })
    const response = await onRequest({ request } as Parameters<typeof onRequest>[0])
    assert.equal(response.status, 410)
    assert.equal(response.headers.get('cache-control'), 'no-store')
    assert.match((await response.json() as { error: string }).error, /no longer collected/)
  }
})
