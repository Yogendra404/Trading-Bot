"""
main.py
-------
Entry point. Runs a simple moving-average crossover strategy loop:
  - fast MA crosses above slow MA  -> open long
  - price hits stop-loss/take-profit -> close position

This is an EXAMPLE strategy meant as a starting point, not
investment advice. Replace `generate_signal()` with your own logic.
"""

import time
import sys

from config import config, validate_config
from logger import get_logger
from client import ExchangeClient
from orders import OrderManager

log = get_logger(__name__)


def moving_average(values: list, period: int) -> float:
    if len(values) < period:
        return None
    return sum(values[-period:]) / period


def generate_signal(closes: list) -> str:
    """Return 'buy', 'sell', or 'hold' based on MA crossover."""
    fast_ma = moving_average(closes, config.fast_ma_period)
    slow_ma = moving_average(closes, config.slow_ma_period)

    if fast_ma is None or slow_ma is None:
        return "hold"

    if fast_ma > slow_ma:
        return "buy"
    elif fast_ma < slow_ma:
        return "sell"
    return "hold"


def run():
    validate_config()
    log.info("Starting trading bot...")
    log.info(
        f"Symbol={config.symbol} Timeframe={config.timeframe} "
        f"DryRun={config.dry_run} Exchange={config.exchange_id}"
    )

    client = ExchangeClient()
    order_manager = OrderManager(client)

    try:
        while True:
            try:
                ohlcv = client.fetch_ohlcv(limit=max(config.slow_ma_period + 5, 50))
                closes = [candle[4] for candle in ohlcv]
                current_price = closes[-1]

                # Manage existing positions first
                order_manager.check_exits(current_price)

                # Generate new signal
                signal = generate_signal(closes)
                log.info(f"Price={current_price:.2f} Signal={signal}")

                if signal == "buy" and not order_manager.open_positions:
                    order_manager.open_long(entry_price=current_price)
                elif signal == "sell":
                    for pos in list(order_manager.open_positions):
                        order_manager.close_position(pos)

            except Exception as loop_err:
                log.error(f"Error during trading loop iteration: {loop_err}")

            time.sleep(config.poll_interval_sec)

    except KeyboardInterrupt:
        log.info("Shutdown signal received. Exiting cleanly.")
        sys.exit(0)


if __name__ == "__main__":
    run()