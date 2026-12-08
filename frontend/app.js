const field = id => document.getElementById(id);
const quote = field('quote');
let latestRequest = 0;

async function refreshQuote() {
  const request = ++latestRequest;
  const url = new URL('/api/demo/quote', location.origin);
  if (['localhost:8080', '127.0.0.1:8080'].includes(url.host)) {
    url.port = '8000';
  }
  url.searchParams.set('price', quote.value);
  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error('讀取失敗');
    const data = await response.json();
    if (request !== latestRequest) return;
    field('price').textContent = data.price.toFixed(2);
    field('target').textContent = data.target.toFixed(2);
    const trend = data.changePercent > 0 ? 'up' : data.changePercent < 0 ? 'down' : '';
    const arrow = trend === 'up' ? '▲ ' : trend === 'down' ? '▼ ' : '';
    field('change').textContent = '相較模擬前收 ' + data.previous.toFixed(2) +
      ' 元，變動 ' + arrow + Math.abs(data.changePercent).toFixed(2) + '%';
    for (const id of ['price', 'change']) field(id).classList.toggle('up', trend === 'up');
    for (const id of ['price', 'change']) field(id).classList.toggle('down', trend === 'down');
    field('notice').textContent = data.triggered
      ? '【模擬】0050 到價提醒。現價 ' + data.price.toFixed(2) +
        ' 元，已達 ' + data.target.toFixed(2) + ' 元門檻。'
      : '等待到價';
  } catch {
    if (request !== latestRequest) return;
    field('price').textContent = '—';
    field('target').textContent = '—';
    for (const id of ['price', 'change']) field(id).className = '';
    field('change').textContent = '無法取得行情，請確認後端已啟動，再調整滑桿重試。';
    field('notice').textContent = '暫無判斷結果';
  }
}

quote.addEventListener('input', refreshQuote);
refreshQuote();
