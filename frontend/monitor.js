const field = id => document.getElementById(id);
const form = field('rules');
const controls = [...form.querySelectorAll('input')];
const storageKey = 'etf-monitor-rules';
let latestRequest = 0;

try {
  const saved = JSON.parse(localStorage.getItem(storageKey)) ?? {};
  for (const input of controls) {
    if (!(input.name in saved)) continue;
    if (input.type === 'checkbox') input.checked = saved[input.name] === true;
    else input.value = saved[input.name];
  }
} catch {
  // 儲存空間被封鎖時，當次仍可查詢。
}

function chart(bars) {
  const canvas = field('history');
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (!bars.length) return;
  const values = bars.map(bar => bar.close);
  const low = Math.min(...values);
  const high = Math.max(...values);
  ctx.strokeStyle = '#17624e';
  ctx.lineWidth = 2;
  ctx.beginPath();
  bars.forEach((bar, index) => {
    const x = 18 + index * (canvas.width - 36) / Math.max(1, bars.length - 1);
    const y = canvas.height - 18 - (bar.close - low) * (canvas.height - 36) / (high - low || 1);
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
  field('prices').replaceChildren(...[...bars].reverse().map(bar => {
    const row = document.createElement('tr');
    row.insertCell().textContent = bar.date;
    row.insertCell().textContent = bar.close.toFixed(2);
    return row;
  }));
}

let rules = Object.fromEntries(controls.map(input =>
  [input.name, input.type === 'checkbox' ? input.checked : input.value]));

async function refresh() {
  const request = ++latestRequest;
  const url = new URL('/api/market', location.origin);
  if (['localhost:8080', '127.0.0.1:8080'].includes(url.host)) url.port = '8000';
  if (rules.targetEnabled) url.searchParams.set('target', rules.target);
  if (rules.averageEnabled) {
    url.searchParams.set('days', rules.days);
    url.searchParams.set('below', rules.below);
  }
  if (rules.dropEnabled) url.searchParams.set('drop', rules.drop);
  try {
    const response = await fetch(url);
    const data = await response.json();
    if (request !== latestRequest) return;
    if (!response.ok) throw new Error(data.error);
    field('price').textContent = data.price.toFixed(2);
    const trend = data.changePercent > 0 ? 'up' : data.changePercent < 0 ? 'down' : '';
    const arrow = trend === 'up' ? '▲ ' : trend === 'down' ? '▼ ' : '';
    field('change').textContent = data.changePercent === null ? '（前收基準不可比較）' :
      `${arrow}${Math.abs(data.changePercent).toFixed(2)}%`;
    for (const id of ['price', 'change']) field(id).classList.toggle('up', trend === 'up');
    for (const id of ['price', 'change']) field(id).classList.toggle('down', trend === 'down');
    const checked = data.checkedAt ? new Date(data.checkedAt).toLocaleString('zh-TW', {
      timeZone: 'Asia/Taipei',
    }) : '尚未確認';
    field('timestamp').textContent = `交易日 ${data.date} · 資料檢查 ${checked}（台北時間）`;
    field('status').textContent = data.eligibleForNotification ? '證交所當日收盤行情' :
      data.sourceAvailable ? '顯示最近可用收盤行情；條件結果僅供預覽' :
      '行情更新未確認，顯示先前紀錄；條件結果僅供預覽';
    chart(data.history.slice(-60));
    field('results').replaceChildren(...data.strategies.map(item => {
      const row = document.createElement('li');
      const condition = item.matched === null ? item.reason : item.matched ? '條件成立' : '條件未成立';
      row.textContent = `${item.name}：${condition}`;
      return row;
    }));
  } catch (error) {
    if (request !== latestRequest) return;
    field('status').textContent = error.message || '目前無法連線，請稍後重試';
    field('results').replaceChildren();
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  for (const input of controls) {
    rules[input.name] = input.type === 'checkbox' ? input.checked : input.value;
  }
  try {
    localStorage.setItem(storageKey, JSON.stringify(rules));
  } catch {
    // 當次設定仍存在記憶體。
  }
  refresh();
});

refresh();
setInterval(refresh, 60_000);
