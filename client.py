"""
client.py
---------
Thin wrapper around ccxt's exchange client. ccxt supports 100+
exchanges (Binance, Coinbase, Kraken, KuCoin, OKX, etc.) through a
single unified API, so switching exchanges is just a config change.
"""

import ccxt

from config import config
from logger import get_logger

log = get_logger(__name__)


class ExchangeClient:
    def __init__(self):
        exchange_class = getattr(ccxt, config.exchange_id, None)
        if exchange_class is None:
            raise ValueError(f"Unknown exchange_id '{config.exchange_id}' (not found in ccxt).")

        creds = {
            "apiKey": config.api_key,
            "secret": config.api_secret,
            "enableRateLimit": True,
        }
        if config.api_passphrase:
            creds["password"] = config.api_passphrase

        self.exchange = exchange_class(creds)
        log.info(f"Initialized exchange client: {config.exchange_id} (dry_run={config.dry_run})")

    def fetch_ohlcv(self, symbol: str = None, timeframe: str = None, limit: int = 100):
        """Fetch recent candlestick data: [timestamp, open, high, low, close, volume]."""
        symbol = symbol or config.symbol
        timeframe = timeframe or config.timeframe
        try:
            return self.exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        except Exception as e:
            log.error(f"Failed to fetch OHLCV for {symbol}: {e}")
            raise

    def fetch_balance(self):
        if config.dry_run:
            log.info("[DRY RUN] Skipping real balance fetch.")
            return {}
        try:
            return self.exchange.fetch_balance()
        except Exception as e:
            log.error(f"Failed to fetch balance: {e}")
            raise

    def fetch_ticker(self, symbol: str = None):
        symbol = symbol or config.symbol
        try:
            return self.exchange.fetch_ticker(symbol)
        except Exception as e:
            log.error(f"Failed to fetch ticker for {symbol}: {e}")
            raise