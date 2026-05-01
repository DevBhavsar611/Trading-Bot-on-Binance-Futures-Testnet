# Binance Futures Testnet Trading Bot

A clean Python 3 trading bot for Binance USDT-M Futures **testnet** that places MARKET, LIMIT, and STOP_LIMIT orders through the REST API.

## Project Structure

```
binance_futures_bot/
  __init__.py
  cli.py
  client.py
  exceptions.py
  logging_config.py
  orders.py
  validators.py
requirements.txt
README.md
.env.example
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set environment variables:

```bash
copy .env.example .env
```

Then fill in your Binance Futures testnet API key and secret.

## Example Commands

```bash
python -m binance_futures_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

```bash
python -m binance_futures_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

```bash
python -m binance_futures_bot.cli --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 70500 --stop-price 71000
```

## Environment Variables

- `BINANCE_API_KEY`
- `BINANCE_API_SECRET`
- `BINANCE_BASE_URL` defaults to `https://testnet.binancefuture.com`

## Logging

All requests, responses, and errors are written to `bot.log` in the project root.

## Notes

- MARKET orders do not need `price`.
- LIMIT orders require `price`.
- STOP_LIMIT orders require both `price` and `stop-price`.
- The bot uses the Binance Futures testnet REST API directly with signed requests.
