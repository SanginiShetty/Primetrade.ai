import logging
from decimal import Decimal
from typing import Any

from binance.exceptions import BinanceAPIException, BinanceRequestException


logger = logging.getLogger(__name__)


def _format_binance_error(error: BinanceAPIException) -> str:
    if error.code == -1121:
        return "Invalid symbol for Binance Futures testnet"
    if error.code in {-2019, -2027, -2028}:
        return "Insufficient balance or margin"
    if error.code in {-1013, -1111}:
        return "Order rejected due to invalid quantity/price precision"
    return f"Binance API error {error.code}: {error.message}"


def place_order(
    client: Any,
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Decimal | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": str(quantity),
    }

    if order_type == "LIMIT":
        payload["price"] = str(price)
        payload["timeInForce"] = "GTC"

    if order_type == "STOP_MARKET":
        payload["stopPrice"] = str(price)

    try:
        logger.info("Placing order: %s", payload)
        order = client.futures_create_order(**payload)
        logger.info("Order response: %s", order)
        return order
    except BinanceAPIException as exc:
        message = _format_binance_error(exc)
        logger.error(message)
        raise RuntimeError(message) from exc
    except BinanceRequestException as exc:
        message = "Network failure while calling Binance API"
        logger.error("%s: %s", message, exc)
        raise RuntimeError(message) from exc
    except Exception as exc:
        logger.exception("Unexpected error placing order")
        raise RuntimeError(f"Unexpected error placing order: {exc}") from exc
