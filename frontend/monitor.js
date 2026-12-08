const field = id => document.getElementById(id);
const form = field('rules');
const controls = [...form.querySelectorAll('input:not([disabled])')];
const storageKey = 'etf-monitor-rules';
let latestRequest = 0;
let latestPrice = null;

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

function css(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function movingAverage(values, period) {
  const out = new Array(values.length).fill(null);
  let sum = 0;
  for (let i = 0; i < values.length; i++) {
    sum += values[i];
    if (i >= period) sum -= values[i - period];
    if (i >= period - 1) out[i] = sum / period;
  }
  return out;
}

function chart(history) {
  const canvas = field('history');
  const width = 960;
  const height = 320;
  const dpr = window.devicePixelRatio || 1;
  if (canvas.width !== width * dpr) {
    canvas.width = width * dpr;
    canvas.height = height * dpr;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, width, height);
  if (!history.length) return;

  const bars = history.slice(-60);
  const start = history.length - bars.length;
  const closes = history.map(bar => bar.close);
  const series = [
    { values: movingAverage(closes, 60).slice(start), color: css('--ma60'), width: 1.5 },
    { values: movingAverage(closes, 20).slice(start), color: css('--ma20'), width: 1.5 },
    { values: movingAverage(closes, 5).slice(start), color: css('--ma5'), width: 1.5 },
    { values: bars.map(bar => bar.close), color: css('--chart'), width: 2 },
  ];

  const known = series.flatMap(item => item.values).filter(value => value !== null);
  const low = Math.min(...known);
  const high = Math.max(...known);
  const padL = 56;
  const padR = 16;
  const padT = 16;
  const padB = 30;
  const x = index => padL + index * (width - padL - padR) / Math.max(1, bars.length - 1);
  const y = value => padT + (high - value) * (height - padT - padB) / ((high - low) || 1);

  ctx.lineWidth = 1;
  ctx.strokeStyle = css('--line');
  ctx.fillStyle = css('--muted');
  ctx.font = '11px system-ui, sans-serif';
  for (let step = 0; step <= 3; step++) {
    const value = low + (high - low) * step / 3;
    const py = Math.round(y(value)) + 0.5;
    ctx.beginPath();
    ctx.moveTo(padL, py);
    ctx.lineTo(width - padR, py);
    ctx.stroke();
    ctx.fillText(value.toFixed(2), 6, py + 4);
  }

  for (const item of series) {
    ctx.strokeStyle = item.color;
    ctx.lineWidth = item.width;
    ctx.beginPath();
    let started = false;
    item.values.forEach((value, index) => {
      if (value === null) {
        started = false;
        return;
      }
      const px = x(index);
      const py = y(value);
      if (started) ctx.lineTo(px, py);
      else {
        ctx.moveTo(px, py);
        started = true;
      }
    });
    ctx.stroke();
  }

  const first = bars[0].date.slice(5);
  const last = bars[bars.length - 1].date.slice(5);
  ctx.fillStyle = css('--muted');
  ctx.fillText(first, padL, height - 8);
  ctx.fillText(last, width - padR - ctx.measureText(last).width, height - 8);

  field('prices').replaceChildren(...[...bars].reverse().map(bar => {
    const row = document.createElement('tr');
    row.insertCell().textContent = bar.date;
    row.insertCell().textContent = bar.close.toFixed(2);
    return row;
  }));
}

function setPill(id, text, variant) {
  const pill = field(id);
  pill.textContent = text;
  pill.className = 'pill ' + variant;
}

function marketSession() {
  const parts = Object.fromEntries(new Intl.DateTimeFormat('en-US', {
    timeZone: 'Asia/Taipei', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false,
  }).formatToParts(new Date()).map(part => [part.type, part.value]));
  const minutes = Number(parts.hour) * 60 + Number(parts.minute);
  const tradingDay = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'].includes(parts.weekday);
  if (tradingDay && minutes >= 9 * 60 && minutes <= 13 * 60 + 30) {
    return { text: '盤中', variant: 'ok' };
  }
  return { text: '盤後', variant: 'muted' };
}

function alertInfo(price, target, kind) {
  if (!price || !target || target <= 0) return { text: '—', width: 0, hit: false };
  const distance = kind === 'buy' ? (price - target) / price * 100 : (target - price) / price * 100;
  if (distance <= 0) {
    return { text: kind === 'buy' ? '已低於目標價' : '已高於目標價', width: 100, hit: true };
  }
  return { text: `還有 ${distance.toFixed(2)}%`, width: Math.max(0, 100 - distance / 25 * 100), hit: false };
}

function updateAlerts() {
  const buy = alertInfo(latestPrice, Number(field('target').value), 'buy');
  const sell = alertInfo(latestPrice, Number(field('sellTarget').value), 'sell');
  for (const [barId, textId, info] of [['buyBar', 'buyDistance', buy], ['sellBar', 'sellDistance', sell]]) {
    const bar = field(barId);
    field(textId).textContent = info.text;
    bar.querySelector('span').style.width = info.width + '%';
    bar.setAttribute('aria-valuenow', Math.round(info.width));
    bar.classList.toggle('hit', info.hit);
  }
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

    latestPrice = data.price;
    const previous = data.history.length >= 2 ? data.history[data.history.length - 2].close : null;
    const points = previous === null ? null : data.price - previous;
    const trend = data.changePercent > 0 ? 'up' : data.changePercent < 0 ? 'down' : '';
    const arrow = trend === 'up' ? '▲ ' : trend === 'down' ? '▼ ' : '';

    field('price').textContent = data.price.toFixed(2);
    if (data.changePercent === null) {
      field('change').textContent = '（前收基準不可比較）';
    } else if (trend === '') {
      field('change').textContent = '0.00（0.00%）';
    } else if (points === null) {
      field('change').textContent = `${arrow}${Math.abs(data.changePercent).toFixed(2)}%`;
    } else {
      field('change').textContent =
        `${arrow}${Math.abs(points).toFixed(2)}（${Math.abs(data.changePercent).toFixed(2)}%）`;
    }
    for (const id of ['price', 'change']) {
      field(id).classList.toggle('up', trend === 'up');
      field(id).classList.toggle('down', trend === 'down');
    }
    field('prevClose').textContent = previous === null ? '—' : previous.toFixed(2);

    const session = marketSession();
    setPill('marketState', session.text, session.variant);
    if (data.eligibleForNotification) setPill('dataState', '收盤行情已確認', 'ok');
    else if (data.sourceAvailable) setPill('dataState', '最近可用行情', 'warn');
    else setPill('dataState', '行情未確認', 'muted');

    const checked = data.checkedAt ? new Date(data.checkedAt).toLocaleString('zh-TW', {
      timeZone: 'Asia/Taipei',
    }) : '尚未確認';
    field('timestamp').textContent = `交易日 ${data.date} · 資料檢查 ${checked}（台北時間）`;
    field('status').textContent = data.eligibleForNotification ? '證交所當日收盤行情' :
      data.sourceAvailable ? '顯示最近可用收盤行情；條件結果僅供預覽' :
      '行情更新未確認，顯示先前紀錄；條件結果僅供預覽';

    chart(data.history);
    updateAlerts();
    field('results').replaceChildren(...data.strategies.map(item => {
      const row = document.createElement('li');
      const condition = item.matched === null ? item.reason : item.matched ? '條件成立' : '條件未成立';
      row.textContent = `${item.name}：${condition}`;
      return row;
    }));
  } catch (error) {
    if (request !== latestRequest) return;
    field('status').textContent = error.message || '目前無法連線，請稍後重試';
    setPill('dataState', '無法取得行情', 'muted');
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

for (const id of ['target', 'sellTarget']) {
  field(id).addEventListener('input', updateAlerts);
}

setPill('marketState', marketSession().text, marketSession().variant);
refresh();
setInterval(refresh, 60_000);
