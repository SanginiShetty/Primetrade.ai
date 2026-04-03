from decimal import Decimal, InvalidOperation


def normalize_symbol(symbol: str) -> str:
    symbol = (symbol or "").strip().upper()
    if not symbol:
        raise ValueError("Symbol is required")
    return symbol


def validate_side(side: str) -> str:
    side = (side or "").strip().upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError("Side must be BUY or SELL")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = (order_type or "").strip().upper()
    if order_type not in {"MARKET", "LIMIT", "STOP_MARKET"}:
        raise ValueError("Order type must be MARKET, LIMIT, or STOP_MARKET")
    return order_type


def parse_positive_decimal(value: str, field_name: str) -> Decimal:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field_name} must be a valid number")

    if decimal_value <= 0:
        raise ValueError(f"{field_name} must be > 0")

    return decimal_value


def validate_order_inputs(order_type: str, quantity: str, price: str | None) -> tuple[Decimal, Decimal | None]:
    qty = parse_positive_decimal(quantity, "Quantity")

    parsed_price = None
    if order_type in {"LIMIT", "STOP_MARKET"}:
        if price is None:
            raise ValueError("Price is required for LIMIT and STOP_MARKET orders")
        parsed_price = parse_positive_decimal(price, "Price")

    return qty, parsed_price
