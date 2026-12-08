const field = id => document.getElementById(id);
const form = field('rules');
const saveButton = field('saveRules');
const rulesStatus = field('rulesStatus');
const marketURL = new URL('/api/market', location.origin);
if (['localhost:8080', '127.0.0.1:8080'].includes(marketURL.host)) marketURL.port = '8000';

let latestRequest = 0;
let latestPrice = null;
let chartHistory = [];
let showCandles = false;
let chartAnimation;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

function fillRules(rules) {
  for (const [fieldName, key] of [
    ['targetEnabled', 'target'], ['sellEnabled', 'sell'],
    ['averageEnabled', 'days'], ['dropEnabled', 'drop'],
  ]) {
    form.elements[fieldName].checked = key in rules;
  }
  for (const [fieldName, key] of [
    ['target', 'target'], ['sellTarget', 'sell'],
    ['days', 'days'], ['below', 'below'], ['drop', 'drop'],
  ]) {
    if (key in rules) form.elements[fieldName].value = rules[key];
  }
  updateAlerts();
}

async function loadRules() {
  try {
    const response = await fetch(marketURL + '?config=1');
    if (!response.ok) throw new Error();
    fillRules((await response.json()).rules);
    saveButton.disabled = false;
  } catch {
    rulesStatus.textContent = '無法載入共用規則，請重新整理後再試。';
  }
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

function hasCandle(bar) {
  return [bar.open, bar.high, bar.low].every(Number.isFinite);
}

function chart(history) {
  const canvas = field('history');
  const width = Math.max(1, Math.round(canvas.clientWidth));
  const height = width < 480 ? 200 : 320;
  const dpr = window.devicePixelRatio || 1;
  const pixelWidth = Math.round(width * dpr);
  const pixelHeight = Math.round(height * dpr);
  if (canvas.width !== pixelWidth) canvas.width = pixelWidth;
  if (canvas.height !== pixelHeight) canvas.height = pixelHeight;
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
  ];
  if (!showCandles) series.push({ values: bars.map(bar => bar.close), color: css('--chart'), width: 2 });

  const known = series.flatMap(item => item.values).filter(value => value !== null);
  if (showCandles) {
    for (const bar of bars) {
      if (hasCandle(bar)) known.push(bar.high, bar.low);
    }
  }
  if (!known.length) return;
  const low = Math.min(...known);
  const high = Math.max(...known);
  const padL = 56;
  const padR = 16;
  const padT = 16;
  const padB = 30;
  const plotWidth = width - padL - padR;
  const candleSpace = plotWidth / bars.length;
  const x = showCandles
    ? index => padL + (index + .5) * candleSpace
    : index => padL + index * plotWidth / Math.max(1, bars.length - 1);
  const y = value => high === low ? (height - padB + padT) / 2
    : padT + (high - value) * (height - padT - padB) / (high - low);

  ctx.lineWidth = 1;
  ctx.strokeStyle = css('--chart-grid');
  ctx.fillStyle = css('--muted');
  ctx.font = '11px system-ui, sans-serif';
  const gridSteps = high === low ? 1 : 4;
  for (let step = 0; step < gridSteps; step++) {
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

  if (showCandles) {
    const up = css('--up');
    const down = css('--down');
    const flat = css('--muted');
    const bodyWidth = Math.min(12, candleSpace * .64);
    ctx.lineWidth = 1;
    bars.forEach((bar, index) => {
      if (!hasCandle(bar)) return;
      const center = x(index);
      const openY = y(bar.open);
      const closeY = y(bar.close);
      const color = bar.close > bar.open ? up : bar.close < bar.open ? down : flat;
      ctx.strokeStyle = color;
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(center, y(bar.high));
      ctx.lineTo(center, y(bar.low));
      ctx.stroke();
      ctx.fillRect(center - bodyWidth / 2, Math.min(openY, closeY), bodyWidth,
                   Math.max(1, Math.abs(openY - closeY)));
    });
  }

  const first = bars[0].date.slice(5);
  const last = bars[bars.length - 1].date.slice(5);
  ctx.fillStyle = css('--muted');
  ctx.fillText(first, padL, height - 8);
  ctx.fillText(last, width - padR - ctx.measureText(last).width, height - 8);
}

function renderHistory() {
  const bars = chartHistory.slice(-60);
  const candleCount = showCandles ? bars.filter(hasCandle).length : 0;
  const note = field('chartNote');
  note.hidden = !showCandles || (bars.length > 0 && candleCount === bars.length);
  note.textContent = candleCount
    ? `已有 ${candleCount} / ${bars.length} 個交易日的日 K 線，其餘待行情來源補齊。`
    : '目前尚無開高低收資料，請稍後再查看日 K 線。';
  field('prices').replaceChildren(...[...bars].reverse().map(bar => {
    const row = document.createElement('tr');
    row.insertCell().textContent = bar.date;
    const keys = showCandles ? ['open', 'high', 'low', 'close'] : ['close'];
    for (const key of keys) row.insertCell().textContent = bar[key]?.toFixed(2) ?? '—';
    return row;
  }));
  chart(chartHistory);
}

function animateChart() {
  chartAnimation?.cancel();
  if (!reduceMotion.matches && chartHistory.length) {
    chartAnimation = field('history').animate(
      [{ opacity: .4 }, { opacity: 1 }],
      { duration: 240, easing: 'ease-out' },
    );
  }
}

function setChartMode(candles) {
  if (candles === showCandles) return;
  showCandles = candles;
  field('closeChart').setAttribute('aria-pressed', String(!candles));
  field('candleChart').setAttribute('aria-pressed', String(candles));
  field('closeLegend').hidden = candles;
  for (const element of document.querySelectorAll('.candle-only')) element.hidden = !candles;
  field('historySummary').textContent = candles ? '查看歷史開高低收' : '查看歷史收盤價';
  field('history').setAttribute('aria-label', candles
    ? '近 60 個交易日的日 K 線與 5、20、60 日均線'
    : '近 60 個交易日收盤價與 5、20、60 日均線');
  renderHistory();
  animateChart();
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
    return { text: '一般交易時段', variant: 'ok' };
  }
  return { text: '一般交易時段外', variant: 'muted' };
}

function alertInfo(price, target, kind) {
  if (!price || !target || target <= 0) return { text: '—', width: 0, hit: false };
  const distance = kind === 'buy' ? (price - target) / price * 100 : (target - price) / price * 100;
  if (distance <= 0) {
    return { text: kind === 'buy' ? '已達買進門檻' : '已達賣出門檻', width: 100, hit: true };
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

async function refresh() {
  const request = ++latestRequest;
  const url = marketURL + '?shared=1';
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

    chartHistory = data.history;
    renderHistory();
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

form.addEventListener('submit', async event => {
  event.preventDefault();
  if (saveButton.disabled) return;
  const inputs = form.elements;
  const rules = {};
  if (inputs.targetEnabled.checked) rules.target = inputs.target.value;
  if (inputs.sellEnabled.checked) rules.sell = inputs.sellTarget.value;
  if (inputs.averageEnabled.checked) {
    rules.days = inputs.days.value;
    rules.below = inputs.below.value;
  }
  if (inputs.dropEnabled.checked) rules.drop = inputs.drop.value;
  saveButton.disabled = true;
  rulesStatus.textContent = '正在儲存共用規則…';
  try {
    const response = await fetch(marketURL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(rules),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    fillRules(data.rules);
    rulesStatus.textContent = '共用規則已儲存，下一輪收盤監控會讀取這份設定。';
    refresh();
  } catch {
    rulesStatus.textContent = '無法儲存共用規則，請確認門檻後重試。';
  } finally {
    saveButton.disabled = false;
  }
});

for (const id of ['target', 'sellTarget']) {
  field(id).addEventListener('input', updateAlerts);
}

setPill('marketState', marketSession().text, marketSession().variant);
window.addEventListener('resize', () => chart(chartHistory));
document.addEventListener('themechange', () => {
  chart(chartHistory);
  animateChart();
});
field('closeChart').addEventListener('click', () => setChartMode(false));
field('candleChart').addEventListener('click', () => setChartMode(true));
loadRules();
refresh();
setInterval(refresh, 60_000);
