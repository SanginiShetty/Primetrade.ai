# Binance Futures Testnet Trading Bot

A clean CLI trading bot for Binance Futures Testnet with clear module boundaries, input validation, and robust error handling.

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
    app.py
  cli.py
  ui.py
  .env
  requirements.txt
  README.md
```

## Setup

1. Create and activate a virtual environment (recommended).
2. Install dependencies:

```bash
pip install -r requirements.txt
### Web UI (Hostable)

```bash
python app.py
```

Open `http://localhost:8000`.
```

3. Populate `.env`:

```env
BINANCE_API_KEY=your_testnet_key
BINANCE_API_SECRET=your_testnet_secret
```

## Run

### Lightweight UI (Desktop)

```bash
python ui.py
```

The UI is a minimal Tkinter desktop panel with dropdowns, input validation, status messages, and an output pane.

### Interactive Mode (Bonus UX)

```bash
python cli.py --interactive
```

This mode provides guided menu-based prompts, validation messages, and a confirmation step before placing the order.

### Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 60000
```

### Stop Market (Bonus)

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --price 60000
```

## Features

- Layered architecture (CLI, validation, API client, order service)
- Supports MARKET, LIMIT, and STOP_MARKET
- BUY and SELL side validation
- Uppercase normalization for symbol/side/type
- Structured logging to `trading_bot.log`
- Explicit handling for common API errors:
  - invalid symbol
  - insufficient margin/balance
  - network failure

## Assumptions

- Binance Futures Testnet account is active.
- API keys are valid and permissions are enabled.
- Symbol and quantity/precision are supported by Binance for the selected market.

## Logs

Execution logs are written to `trading_bot.log`.

## Hosting For Assignment

### Render (recommended)

1. Push this folder to GitHub.
2. Create a new **Web Service** on Render and connect your repo.
3. Set:
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `gunicorn app:app`
4. Add environment variables in Render dashboard:
  - `BINANCE_API_KEY`
  - `BINANCE_API_SECRET`
5. Deploy and open your Render URL.

### Railway

1. Create a new project from your GitHub repo.
2. Set start command to `gunicorn app:app`.
3. Add env vars:
  - `BINANCE_API_KEY`
  - `BINANCE_API_SECRET`
4. Deploy and use generated public URL.
