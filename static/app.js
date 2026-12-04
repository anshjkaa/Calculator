const expressionDisplay = document.querySelector('#expression-display');
const resultDisplay = document.querySelector('#result-display');
const message = document.querySelector('#message');
const historyList = document.querySelector('#history-list');
let expression = '';
let justCalculated = false;
let history = JSON.parse(localStorage.getItem('rose-history') || '[]');

const pretty = value => value.replaceAll('*', '×').replaceAll('/', '÷').replaceAll('-', '−');
const render = () => { expressionDisplay.textContent = expression ? pretty(expression) : '0'; };
const setMessage = text => { message.textContent = text; if (text) setTimeout(() => { if (message.textContent === text) message.textContent = ''; }, 2200); };
const formatResult = value => Number.isInteger(value) ? String(value) : String(Number(value.toPrecision(12)));
const renderHistory = () => {
  historyList.replaceChildren();
  if (!history.length) { historyList.innerHTML = '<div class="empty-history"><span class="history-glyph">↗</span><p>Your calculations will<br>appear here.</p></div>'; return; }
  history.forEach(item => {
    const row = document.createElement('button'); row.className = 'history-item'; row.type = 'button'; row.title = 'Reuse this result';
    const exp = document.createElement('div'); exp.className = 'history-expression'; exp.textContent = pretty(item.expression);
    const val = document.createElement('div'); val.className = 'history-result'; val.textContent = `= ${item.result}`;
    row.append(exp, val); row.addEventListener('click', () => { expression = item.result; justCalculated = true; resultDisplay.textContent = item.result; render(); }); historyList.append(row);
  });
};
const addHistory = (expr, result) => { history.unshift({expression: expr, result}); history = history.slice(0, 30); localStorage.setItem('rose-history', JSON.stringify(history)); renderHistory(); };
async function calculate() {
  if (!expression || justCalculated) return;
  try {
    const response = await fetch('/api/calculate', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({expression})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Could not calculate that expression.');
    const result = formatResult(data.result); resultDisplay.textContent = result;
    resultDisplay.classList.remove('pulse'); void resultDisplay.offsetWidth; resultDisplay.classList.add('pulse');
    addHistory(expression, result); expression = result; justCalculated = true; render();
  } catch (error) { setMessage(error.message); }
}
function append(value) {
  if (justCalculated && /[0-9.(]/.test(value)) expression = '';
  justCalculated = false; expression += value; render();
}
function act(action) {
  if (action === 'clear') { expression = ''; resultDisplay.textContent = '0'; setMessage(''); justCalculated = false; render(); return; }
  if (action === 'backspace') { expression = expression.slice(0, -1); justCalculated = false; render(); return; }
  if (action === 'decimal') { append('.'); return; }
  if (action === 'left-paren' || action === 'right-paren') { append(action === 'left-paren' ? '(' : ')'); return; }
  if (action === 'equals') { calculate(); return; }
  if (action === 'sign') {
    if (!expression) expression = '-';
    else if (justCalculated) expression = `-(${expression})`;
    else expression = `-(${expression})`;
    justCalculated = false; render(); return;
  }
  if (action === 'percent') { if (expression) { expression = `(${expression})/100`; justCalculated = false; render(); } return; }
  if (action === 'sqrt') { if (expression) { expression = `(${expression})**0.5`; justCalculated = false; render(); } return; }
  if (action === 'square') { if (expression) { expression = `(${expression})**2`; justCalculated = false; render(); } return; }
}
document.querySelector('#keypad').addEventListener('click', event => {
  const button = event.target.closest('button'); if (!button) return;
  if (button.dataset.value) append(button.dataset.value); else act(button.dataset.action);
});
document.addEventListener('keydown', event => {
  if (/^[0-9.+*/()%-]$/.test(event.key)) { event.preventDefault(); append(event.key); }
  else if (event.key === 'Enter' || event.key === '=') { event.preventDefault(); calculate(); }
  else if (event.key === 'Backspace') { event.preventDefault(); act('backspace'); }
  else if (event.key === 'Escape') act('clear');
});
document.querySelector('#clear-history').addEventListener('click', () => { history = []; localStorage.removeItem('rose-history'); renderHistory(); });
document.querySelector('#copy-button').addEventListener('click', async () => {
  const value = resultDisplay.textContent;
  try { await navigator.clipboard.writeText(value); setMessage('Result copied'); document.querySelector('#copy-button').innerHTML = 'COPIED <span>✓</span>'; setTimeout(() => { document.querySelector('#copy-button').innerHTML = 'COPY <span>↗</span>'; }, 1400); }
  catch { setMessage('Clipboard access is unavailable'); }
});
const themeToggle = document.querySelector('#theme-toggle');
const applyTheme = dark => { document.documentElement.classList.toggle('dark', dark); document.querySelector('#theme-icon').textContent = dark ? '☀' : '☾'; themeToggle.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme'); localStorage.setItem('rose-dark', dark ? '1' : '0'); };
applyTheme(localStorage.getItem('rose-dark') === '1'); themeToggle.addEventListener('click', () => applyTheme(!document.documentElement.classList.contains('dark')));
renderHistory(); render();
