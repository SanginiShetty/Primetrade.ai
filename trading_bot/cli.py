import argparse
from pprint import pformat

from bot.client import get_client
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import (
    normalize_symbol,
    validate_order_inputs,
    validate_order_type,
    validate_side,
)


SIDES = ["BUY", "SELL"]
ORDER_TYPES = ["MARKET", "LIMIT", "STOP_MARKET"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", required=False, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=False, help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=False, help="MARKET | LIMIT | STOP_MARKET")
    parser.add_argument("--quantity", required=False, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", required=False, help="Required for LIMIT and STOP_MARKET")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Open guided prompts instead of passing all flags",
    )
    return parser


def _prompt_choice(label: str, choices: list[str]) -> str:
    while True:
        print(f"\n{label}:")
        for index, value in enumerate(choices, start=1):
            print(f"  {index}. {value}")

        selected = input("Select option number: ").strip()
        if selected.isdigit() and 1 <= int(selected) <= len(choices):
            return choices[int(selected) - 1]

        print("Invalid selection. Please choose a valid number.")


def _prompt_validated(label: str, validator) -> str:
    while True:
        value = input(f"{label}: ").strip()
        try:
            return validator(value)
        except ValueError as exc:
            print(f"Invalid input: {exc}")


def _collect_interactive_inputs() -> tuple[str, str, str, str, str | None]:
    print("\n=== Interactive Order Entry ===")
    symbol = _prompt_validated("Symbol (e.g. BTCUSDT)", normalize_symbol)
    side = _prompt_choice("Side", SIDES)
    order_type = _prompt_choice("Order Type", ORDER_TYPES)

    quantity = _prompt_validated("Quantity", lambda val: str(validate_order_inputs(order_type, val, "1")[0]))

    price = None
    if order_type in {"LIMIT", "STOP_MARKET"}:
        price = _prompt_validated("Price", lambda val: str(validate_order_inputs(order_type, "1", val)[1]))

    return symbol, side, order_type, quantity, price


def _resolve_inputs(args: argparse.Namespace) -> tuple[str, str, str, str, str | None]:
    if args.interactive:
        return _collect_interactive_inputs()

    missing = []
    if not args.symbol:
        missing.append("--symbol")
    if not args.side:
        missing.append("--side")
    if not args.order_type:
        missing.append("--type")
    if not args.quantity:
        missing.append("--quantity")
    if missing:
        raise ValueError(
            "Missing required arguments: "
            + ", ".join(missing)
            + ". Use --interactive for guided mode."
        )

    return args.symbol, args.side, args.order_type, args.quantity, args.price


def main() -> None:
    setup_logger()
    parser = build_parser()
    args = parser.parse_args()

    try:
        symbol_input, side_input, order_type_input, quantity_input, price_input = _resolve_inputs(args)

        symbol = normalize_symbol(symbol_input)
        side = validate_side(side_input)
        order_type = validate_order_type(order_type_input)
        quantity, price = validate_order_inputs(order_type, quantity_input, price_input)

        client = get_client()

        print("\n=== ORDER REQUEST ===")
        print(
            pformat(
                {
                    "symbol": symbol,
                    "side": side,
                    "type": order_type,
                    "quantity": str(quantity),
                    "price": str(price) if price is not None else None,
                }
            )
        )

        confirm = input("\nProceed with this order? (y/N): ").strip().lower()
        if confirm not in {"y", "yes"}:
            print("Order cancelled by user")
            raise SystemExit(0)

        order = place_order(client, symbol, side, order_type, quantity, price)

        print("\n=== ORDER RESPONSE ===")
        print(f"Order ID    : {order.get('orderId')}")
        print(f"Status      : {order.get('status')}")
        print(f"Executed Qty: {order.get('executedQty')}")
        print(f"Avg Price   : {order.get('avgPrice', 'N/A')}")
        print("\nOrder placed successfully")

    except Exception as exc:
        print(f"\nError: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
