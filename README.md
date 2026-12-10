# Rosé Calculator

Rosé Calculator is a polished, responsive calculator with a safe Python backend and a preserved terminal interface. It supports everyday arithmetic while keeping calculation history and theme preferences in the browser.

## Features

- Addition, subtraction, multiplication, division, modulus, powers, square roots, percentages, parentheses, unary signs, and decimals
- Operator precedence, keyboard input, clear, backspace, result reuse, copy result, and calculation history
- Persistent light and dark Rosé themes
- Safe arithmetic parsing with Python's `ast` module; the application never uses `eval()`
- Request validation, bounded expressions/results, JSON error responses, and static-file path protection
- Responsive desktop, tablet, and mobile layouts
- Original terminal calculator in `calculator.py`

## Technology

- Python 3.9+ standard library (`http.server`, `ast`, `json`)
- Semantic HTML5, CSS, and vanilla JavaScript
- `pytest` for tests and `ruff` for linting

## Architecture

The browser owns the calculator display, input controls, themes, clipboard interaction, and local history. It sends an arithmetic expression to `POST /api/calculate`. The standard-library HTTP server validates the request and delegates safe AST evaluation to `calculator.py`. The same module exposes the terminal calculator operations.

```mermaid
flowchart LR
    Browser[HTML CSS JavaScript] -->|POST JSON expression| Server[Python HTTP server]
    Server --> Validator[Request validation]
    Validator --> Evaluator[Restricted AST evaluator]
    Evaluator --> Response[JSON result or error]
    Response --> Browser
    Terminal[Terminal interface] --> Operations[Calculator operations]
    Evaluator --> Operations
```

## Project structure

```text
Calculator/
├── app.py                    # Standard-library HTTP server and JSON API
├── calculator.py             # Safe evaluator, operations, and terminal UI
├── requirements.txt          # Runtime dependency note: standard library only
├── requirements-dev.txt      # pytest and Ruff
├── pyproject.toml            # Ruff configuration
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_calculator.py
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── .github/workflows/ci.yml
├── .editorconfig
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.9 or newer
- A modern browser with JavaScript enabled
- Git, if cloning from GitHub

## Installation

```bash
git clone https://github.com/anshjkaa/Calculator.git
cd Calculator
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

The application itself has no third-party runtime dependencies. Installing the development requirements enables testing and linting.

## Run the web application

```bash
python app.py
```

Open <http://127.0.0.1:8000> in a browser. Stop the server with `Ctrl+C`.

## Run the terminal calculator

```bash
python calculator.py
```

Choose an operation from the menu and follow the prompts. The web and terminal interfaces share the arithmetic operations but do not share browser history.

## API

### `POST /api/calculate`

Send JSON with a string expression and the `application/json` content type:

```bash
curl -X POST http://127.0.0.1:8000/api/calculate \
  -H 'Content-Type: application/json' \
  -d '{"expression":"(12 + 8) / 4"}'
```

Successful response:

```json
{"result": 5.0}
```

Expressions are limited to 256 characters, requests to 2 KiB, and exponents to an absolute value of 100. Supported operators are `+`, `-`, `*`, `/`, `%`, and `**`, with parentheses and unary `+`/`-`.

### Error handling

The API returns JSON errors with appropriate client status codes:

- `400` for malformed JSON, missing or invalid expressions, division by zero, and unsupported arithmetic
- `404` for unknown paths
- `405` for unsupported HTTP methods
- `411` when `Content-Length` is missing
- `413` for oversized request bodies
- `415` for non-JSON request bodies

## Screenshots

Screenshot capture was attempted against the running application, but the available browser automation host was unavailable in this environment. No placeholder or fabricated images are included. Capture the light theme, dark theme, result/history state, and mobile layout locally and add them under `screenshots/` when a browser screenshot surface is available.

## Testing

Run the complete test suite and lint checks:

```bash
python -m pytest
python -m ruff check .
```

The GitHub Actions workflow runs both commands on pushes to `main` and pull requests. No external secrets are required.

## Security

- Arithmetic is evaluated from a restricted AST allowlist rather than executed as Python code.
- File requests are resolved under `static/` and cannot traverse outside that directory.
- Request content type, size, shape, expression length, exponent size, and finite numeric results are validated.
- No credentials, environment variables, or application data files are required.
- This project is intended for local development and should be placed behind a production-grade server before public deployment.

## Future improvements

- Add browser-level interaction tests for keyboard and theme behavior.
- Add an optional production deployment configuration with explicit security headers.
- Consider a dedicated expression grammar if the supported operator set grows.

## Learning outcomes

This project demonstrates safe expression evaluation, standard-library HTTP handling, client/server validation, accessible responsive UI work, browser persistence, automated testing, and CI configuration without a web framework.

## Author

Created by [Anshika Singh](https://github.com/anshjkaa).
