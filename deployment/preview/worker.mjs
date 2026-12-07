export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith('/api/')) return env.ASSETS.fetch(request);

    const headers = { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' };
    if (!['/api/market', '/api/demo/quote'].includes(url.pathname)) {
      return Response.json({ error: '找不到資源' }, { status: 404, headers });
    }
    if (!['GET', 'HEAD'].includes(request.method)) {
      return Response.json({ error: '預覽站僅提供讀取' }, {
        status: 405, headers: { ...headers, Allow: 'GET, HEAD' },
      });
    }

    const upstream = new URL(url.pathname + url.search, 'https://0050.minerdog.qzz.io');
    try {
      const response = await fetch(upstream, {
        method: request.method,
        headers: { Accept: 'application/json' },
        redirect: 'manual',
        signal: AbortSignal.timeout(15000),
      });
      if (response.status >= 300 && response.status < 400) {
        return Response.json({ error: '行情服務回傳非預期的轉址' }, { status: 502, headers });
      }
      return new Response(response.body, {
        status: response.status,
        headers: {
          ...headers,
          'Content-Type': response.headers.get('content-type') || 'application/json; charset=utf-8',
        },
      });
    } catch {
      return Response.json({ error: '暫時無法讀取行情，請稍後重試' }, { status: 502, headers });
    }
  },
};
