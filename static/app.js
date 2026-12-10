const expressionDisplay = document.querySelector('#expression-display');
const resultDisplay = document.querySelector('#result-display');
const message = document.querySelector('#message');
const historyList = document.querySelector('#history-list');
const themeToggle = document.querySelector('#theme-toggle');

const HISTORY_KEY = 'rose-history';
const THEME_KEY = 'rose-dark';
const MAX_HISTORY_ITEMS = 30;
let expression = '';
let justCalculated = false;
let history = loadHistory();

function readStorage(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function writeStorage(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch {
    setMessage('Browser storage is unavailable');
  }
}

function removeStorage(key) {
  try {
    localStorage.removeItem(key);
  } catch {
    setMessage('Browser storage is unavailable');
  }
}

function pretty(value) {
  return value.replaceAll('*', '×').replaceAll('/', '÷').replaceAll('-', '−');
}

function loadHistory() {
  try {
    const stored = JSON.parse(readStorage(HISTORY_KEY) || '[]');
    if (!Array.isArray(stored)) return [];
    return stored.filter((item) => (
      item && typeof item.expression === 'string' && typeof item.result === 'string'
    )).slice(0, MAX_HISTORY_ITEMS);
  } catch {
    removeStorage(HISTORY_KEY);
    return [];
  }
}

function render() {
  expressionDisplay.textContent = expression ? pretty(expression) : '0';
}

function setMessage(text) {
  message.textContent = text;
  if (text) {
    window.setTimeout(() => {
      if (message.textContent === text) message.textContent = '';
    }, 2200);
  }
}

function formatResult(value) {
  if (!Number.isFinite(value)) throw new Error('The result is outside the supported range.');
  return Number.isInteger(value) ? String(value) : String(Number(value.toPrecision(12)));
}

function renderHistory() {
  historyList.replaceChildren();
  if (!history.length) {
    const empty = document.createElement('div');
    empty.className = 'empty-history';
    const glyph = document.createElement('span');
    glyph.className = 'history-glyph';
    glyph.textContent = '↗';
    const text = document.createElement('p');
    text.append('Your calculations will', document.createElement('br'), 'appear here.');
    empty.append(glyph, text);
    historyList.append(empty);
    return;
  }

  history.forEach((item) => {
    const row = document.createElement('button');
    row.className = 'history-item';
    row.type = 'button';
    row.title = 'Reuse this result';
    const exp = document.createElement('div');
    exp.className = 'history-expression';
    exp.textContent = pretty(item.expression);
    const value = document.createElement('div');
    value.className = 'history-result';
    value.textContent = `= ${item.result}`;
    row.append(exp, value);
    row.addEventListener('click', () => {
      expression = item.result;
      justCalculated = true;
      resultDisplay.textContent = item.result;
      render();
    });
    historyList.append(row);
  });
}

function addHistory(expressionValue, result) {
  history = [{ expression: expressionValue, result }, ...history].slice(0, MAX_HISTORY_ITEMS);
  writeStorage(HISTORY_KEY, JSON.stringify(history));
  renderHistory();
}

async function calculate() {
  if (!expression || justCalculated) return;
  setMessage('');
  const calculateButton = document.querySelector('[data-action="equals"]');
  calculateButton.disabled = true;
  try {
    const response = await fetch('/api/calculate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expression }),
    });
    let data;
    try {
      data = await response.json();
    } catch {
      throw new Error('The server returned an invalid response.');
    }
    if (!response.ok) throw new Error(data.error || 'Could not calculate that expression.');
    const result = formatResult(data.result);
    resultDisplay.textContent = result;
    resultDisplay.classList.remove('pulse');
    void resultDisplay.offsetWidth;
    resultDisplay.classList.add('pulse');
    addHistory(expression, result);
    expression = result;
    justCalculated = true;
    render();
  } catch (error) {
    setMessage(error instanceof Error ? error.message : 'Could not calculate that expression.');
  } finally {
    calculateButton.disabled = false;
  }
}

function append(value) {
  if (justCalculated && /[0-9.(]/.test(value)) expression = '';
  justCalculated = false;
  expression += value;
  render();
}

function act(action) {
  if (action === 'clear') {
    expression = '';
    resultDisplay.textContent = '0';
    setMessage('');
    justCalculated = false;
    render();
    return;
  }
  if (action === 'backspace') {
    expression = expression.slice(0, -1);
    justCalculated = false;
    render();
    return;
  }
  if (action === 'decimal') return append('.');
  if (action === 'left-paren' || action === 'right-paren') return append(action === 'left-paren' ? '(' : ')');
  if (action === 'equals') return calculate();
  if (action === 'sign') {
    expression = expression ? `-(${expression})` : '-';
    justCalculated = false;
    render();
    return;
  }
  if (action === 'percent' && expression) expression = `(${expression})/100`;
  if (action === 'sqrt' && expression) expression = `(${expression})**0.5`;
  if (action === 'square' && expression) expression = `(${expression})**2`;
  justCalculated = false;
  render();
}

function applyTheme(isDark) {
  document.documentElement.classList.toggle('dark', isDark);
  document.querySelector('#theme-icon').textContent = isDark ? '☀' : '☾';
  themeToggle.setAttribute('aria-label', isDark ? 'Switch to light theme' : 'Switch to dark theme');
  writeStorage(THEME_KEY, isDark ? '1' : '0');
}

document.querySelector('#keypad').addEventListener('click', (event) => {
  const button = event.target.closest('button');
  if (!button) return;
  if (button.dataset.value) append(button.dataset.value);
  else act(button.dataset.action);
});

document.addEventListener('keydown', (event) => {
  if (/^[0-9.+*/()%-]$/.test(event.key)) {
    event.preventDefault();
    append(event.key);
  } else if (event.key === 'Enter' || event.key === '=') {
    event.preventDefault();
    calculate();
  } else if (event.key === 'Backspace') {
    event.preventDefault();
    act('backspace');
  } else if (event.key === 'Escape') {
    act('clear');
  }
});

document.querySelector('#clear-history').addEventListener('click', () => {
  history = [];
  removeStorage(HISTORY_KEY);
  renderHistory();
});

document.querySelector('#copy-button').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(resultDisplay.textContent);
    setMessage('Result copied');
    document.querySelector('#copy-button').textContent = 'COPIED ✓';
    window.setTimeout(() => { document.querySelector('#copy-button').textContent = 'COPY ↗'; }, 1400);
  } catch {
    setMessage('Clipboard access is unavailable');
  }
});

themeToggle.addEventListener('click', () => applyTheme(!document.documentElement.classList.contains('dark')));

applyTheme(readStorage(THEME_KEY) === '1');
renderHistory();
render();
