"""
config.py
---------
Centralized configuration loader. Reads settings from a .env file
so secrets (API keys) never live in source code.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load variables from .env into the process environment
load_dotenv()


def _get_bool(key: str, default: bool = False) -> bool:
    val = os.getenv(key)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def _get_float(key: str, default: float) -> float:
    val = os.getenv(key)
    try:
        return float(val) if val is not None else default
    except ValueError:
        return default


def _get_int(key: str, default: int) -> int:
    val = os.getenv(key)
    try:
        return int(val) if val is not None else default
    except ValueError:
        return default


@dataclass(frozen=True)
class Config:
    # --- Exchange credentials ---
    exchange_id: str = os.getenv("EXCHANGE_ID", "binance")
    api_key: str = os.getenv("API_KEY", "")
    api_secret: str = os.getenv("API_SECRET", "")
    api_passphrase: str = os.getenv("API_PASSPHRASE", "")  # some exchanges need this (e.g. KuCoin, OKX)

    # --- Market / trading params ---
    symbol: str = os.getenv("SYMBOL", "BTC/USDT")
    timeframe: str = os.getenv("TIMEFRAME", "1m")
    order_size: float = _get_float("ORDER_SIZE", 0.001)  # base currency amount per trade

    # --- Strategy params (simple moving-average crossover example) ---
    fast_ma_period: int = _get_int("FAST_MA_PERIOD", 9)
    slow_ma_period: int = _get_int("SLOW_MA_PERIOD", 21)

    # --- Risk controls ---
    max_open_positions: int = _get_int("MAX_OPEN_POSITIONS", 1)
    stop_loss_pct: float = _get_float("STOP_LOSS_PCT", 0.02)   # 2%
    take_profit_pct: float = _get_float("TAKE_PROFIT_PCT", 0.04)  # 4%

    # --- Runtime behavior ---
    poll_interval_sec: int = _get_int("POLL_INTERVAL_SEC", 60)
    dry_run: bool = _get_bool("DRY_RUN", True)  # SAFETY: no real orders unless explicitly disabled

    # --- Logging ---
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "logs/bot.log")


config = Config()


def validate_config() -> None:
    """Basic sanity checks before the bot starts trading."""
    if not config.dry_run and (not config.api_key or not config.api_secret):
        raise ValueError(
            "DRY_RUN is disabled but API_KEY/API_SECRET are missing. "
            "Set them in .env or re-enable DRY_RUN=true."
        )
    if config.fast_ma_period >= config.slow_ma_period:
        raise ValueError("FAST_MA_PERIOD must be smaller than SLOW_MA_PERIOD.")
    if config.order_size <= 0:
        raise ValueError("ORDER_SIZE must be greater than 0.")