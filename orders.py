"""
orders.py
---------
Order placement and basic position/risk management. Respects
config.dry_run so no real orders are sent unless explicitly enabled.
"""

from dataclasses import dataclass
from typing import Optional

from config import config
from logger import get_logger

log = get_logger(__name__)


@dataclass
class Position:
    symbol: str
    side: str          # "long" or "short"
    entry_price: float
    amount: float
    stop_loss: float
    take_profit: float


class OrderManager:
    def __init__(self, client):
        self.client = client
        self.open_positions: list[Position] = []

    def _within_position_limit(self) -> bool:
        return len(self.open_positions) < config.max_open_positions

    def place_market_order(self, side: str, symbol: str = None, amount: float = None) -> Optional[dict]:
        """
        Place a market buy/sell order.
        side: "buy" or "sell"
        """
        symbol = symbol or config.symbol
        amount = amount or config.order_size

        if config.dry_run:
            log.info(f"[DRY RUN] Would place {side.upper()} market order: {amount} {symbol}")
            return {"dry_run": True, "side": side, "symbol": symbol, "amount": amount}

        try:
            order = self.client.exchange.create_order(
                symbol=symbol, type="market", side=side, amount=amount
            )
            log.info(f"Placed {side.upper()} order: {order.get('id')} for {amount} {symbol}")
            return order
        except Exception as e:
            log.error(f"Order placement failed ({side} {amount} {symbol}): {e}")
            return None

    def open_long(self, entry_price: float, symbol: str = None, amount: float = None) -> Optional[Position]:
        if not self._within_position_limit():
            log.warning("Max open positions reached; skipping new long entry.")
            return None

        symbol = symbol or config.symbol
        amount = amount or config.order_size

        order = self.place_market_order("buy", symbol, amount)
        if order is None:
            return None

        position = Position(
            symbol=symbol,
            side="long",
            entry_price=entry_price,
            amount=amount,
            stop_loss=entry_price * (1 - config.stop_loss_pct),
            take_profit=entry_price * (1 + config.take_profit_pct),
        )
        self.open_positions.append(position)
        log.info(
            f"Opened LONG {symbol} @ {entry_price:.2f} "
            f"(SL={position.stop_loss:.2f}, TP={position.take_profit:.2f})"
        )
        return position

    def close_position(self, position: Position) -> Optional[dict]:
        side = "sell" if position.side == "long" else "buy"
        order = self.place_market_order(side, position.symbol, position.amount)
        if order is not None and position in self.open_positions:
            self.open_positions.remove(position)
            log.info(f"Closed {position.side.upper()} {position.symbol} position.")
        return order

    def check_exits(self, current_price: float) -> None:
        """Check all open positions against stop-loss / take-profit levels."""
        for position in list(self.open_positions):
            if position.side == "long":
                if current_price <= position.stop_loss:
                    log.info(f"Stop-loss hit for {position.symbol} @ {current_price:.2f}")
                    self.close_position(position)
                elif current_price >= position.take_profit:
                    log.info(f"Take-profit hit for {position.symbol} @ {current_price:.2f}")
                    self.close_position(position)