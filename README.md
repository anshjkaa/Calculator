# Rosé Calculator

A polished, responsive pink calculator with a safe Python calculation backend. The original terminal calculator remains available.

## Features

- Add, subtract, multiply, divide, modulus, powers, square roots, percentages, parentheses and unary sign changes
- Decimal input, operator precedence, chaining, keyboard controls and clear/backspace
- Calculation history with result reuse and clearing
- Copy result and persistent light/dark rose themes
- Safe arithmetic expression parsing with validation and division-by-zero handling
- Responsive layout for desktop, tablet and mobile

## Technology

- Python 3 standard library
- HTML, CSS and vanilla JavaScript
- Python `ast` parser for restricted arithmetic; no `eval`

## Architecture

The browser handles display, input, theme preference, clipboard and local history. It posts arithmetic expressions to `POST /api/calculate`; the Python standard-library HTTP server validates and evaluates a restricted Python syntax tree using the existing calculator module. The terminal interface remains in `calculator.py`.

## Project structure

```text
Calculator/
├── app.py                 # Flask app and calculation endpoint
├── calculator.py          # Existing operations, CLI and safe expression parser
├── requirements.txt
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── README.md
```

## Install and run

```bash
cd /Users/anshikasingh/Documents/GitHub/Calculator
python3 -m venv .venv
source .venv/bin/activate
python app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). No external packages are required. To run the original terminal calculator instead, use `python3 calculator.py`.

## Example calculations

- `2.5 + 3` → `5.5`
- `(12 + 8) / 4` → `5`
- `17 % 5` → `2`
- `2 ** 3` → `8`
- `(81) ** 0.5` → `9`
- `25 / 100` → `0.25`

## Screenshots

Screenshots can be added here after launching the app at the URL above.
