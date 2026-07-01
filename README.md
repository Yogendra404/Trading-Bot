# Trading Bot

A minimal, extensible crypto trading bot skeleton built on [ccxt](https://github.com/ccxt/ccxt)
(supports 100+ exchanges through one unified API). Ships with a simple
moving-average crossover strategy as a starting example — swap in your
own logic in `main.py`.

## Structure

```
trading_bot/
│
├── client.py       # Exchange API wrapper (ccxt)
├── orders.py        # Order placement & position/risk management
├── logger.py         # Console + rotating file logging
├── config.py         # Loads settings from .env
├── main.py            # Entry point / strategy loop
├── .env                # Your secrets & settings (never commit real keys)
├── README.md
├── requirements.txt
└── logs/
      bot.log
```

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure `.env`**
   Fill in your exchange, API credentials, symbol, and strategy parameters.
   By default `DRY_RUN=true` — the bot will log what it *would* do without
   placing real orders. This is the safest way to test.

3. **Run**
   ```bash
   python main.py
   ```

## Going live

Once you're confident in the strategy's behavior in dry-run mode:

1. Set `DRY_RUN=false` in `.env`.
2. Make sure `API_KEY` and `API_SECRET` are valid and have trading
   permissions enabled on your exchange account.
3. Start with a very small `ORDER_SIZE` to confirm real order execution
   works as expected before scaling up.

## Safety notes

- **This is a starting template, not a production-ready or profitable
  strategy.** The included moving-average crossover logic is for
  illustration only.
- Always test extensively in dry-run mode and/or on an exchange
  testnet before trading with real funds.
- Never commit your real `.env` file (with live API keys) to version
  control — add it to `.gitignore`.
- Use API keys with **trading-only** permissions (disable withdrawal
  permissions) as a safety precaution.
- Set `STOP_LOSS_PCT` and `MAX_OPEN_POSITIONS` conservatively while
  you evaluate the bot.

## Extending

- **New strategy**: edit `generate_signal()` in `main.py`.
- **New exchange**: change `EXCHANGE_ID` in `.env` to any exchange
  id supported by ccxt (e.g. `coinbase`, `kraken`, `kucoin`, `okx`).
- **More risk controls**: extend `orders.py`'s `OrderManager`.