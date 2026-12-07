import assert from 'node:assert/strict';
import { test } from 'node:test';
import worker from './worker.mjs';

const env = { ASSETS: { fetch: async () => new Response('static asset') } };

test('只有公開讀取端點可轉接，保留查詢且不傳送使用者憑證', async t => {
  t.mock.method(globalThis, 'fetch', async (url, options) => Response.json({
    upstream: String(url),
    cookie: new Headers(options.headers).get('cookie'),
    authorization: new Headers(options.headers).get('authorization'),
  }));
  for (const path of ['/api/market?target=98&days=20', '/api/demo/quote?price=98']) {
    const response = await worker.fetch(new Request('https://preview.example' + path, {
      headers: { cookie: 'private=1', authorization: 'Bearer private' },
    }), env);
    assert.deepEqual(await response.json(), {
      upstream: 'https://0050.minerdog.qzz.io' + path,
      cookie: null,
      authorization: null,
    });
    assert.equal(response.headers.get('cache-control'), 'no-store');
    assert.equal(response.headers.get('x-robots-tag'), 'noindex');
  }
});

test('禁止未知 API 與寫入請求，避免轉送到後端', async t => {
  t.mock.method(globalThis, 'fetch', async () => { throw new Error('不得連線'); });
  for (const [path, method, status] of [
    ['/api/private', 'GET', 404],
    ['/api/market', 'POST', 405],
    ['/api/demo/quote', 'PUT', 405],
  ]) {
    const response = await worker.fetch(new Request('https://preview.example' + path, { method }), env);
    assert.equal(response.status, status);
  }
});

test('上游離線時回傳可辨識的 JSON 錯誤', async t => {
  t.mock.method(globalThis, 'fetch', async () => { throw new Error('offline'); });
  const response = await worker.fetch(new Request('https://preview.example/api/market'), env);
  assert.equal(response.status, 502);
  assert.ok((await response.json()).error);
});

test('非 API 請求仍可取得前端靜態檔案', async () => {
  const response = await worker.fetch(new Request('https://preview.example/'), env);
  assert.equal(await response.text(), 'static asset');
});
