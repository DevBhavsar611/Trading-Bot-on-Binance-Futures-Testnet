"""Command-line entry point for Binance Futures testnet trading."""

from __future__ import annotations

import argparse
import sys

from .client import BinanceFuturesClient, load_credentials_from_env
from .exceptions import BinanceBotError, ValidationError
from .logging_config import setup_logging
from .orders import OrderService, format_order_result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="binance-futures-bot",
        description="Place Binance USDT-M Futures testnet orders.",
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, for example BTCUSDT.")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], help="Order side.")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT"],
        help="Order type.",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity.")
    parser.add_argument("--price", help="Limit price. Required for LIMIT and STOP_LIMIT orders.")
    parser.add_argument("--stop-price", dest="stop_price", help="Stop price for STOP_LIMIT orders.")
    parser.add_argument(
        "--base-url",
        default=None,
        help="Override Binance base URL. Defaults to the testnet endpoint or BINANCE_BASE_URL.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    logger = setup_logging()
    api_key, api_secret, env_base_url = load_credentials_from_env()
    base_url = args.base_url or env_base_url

    if not api_key or not api_secret:
        parser.error("BINANCE_API_KEY and BINANCE_API_SECRET must be set in the environment.")

    client = BinanceFuturesClient(
        api_key=api_key,
        api_secret=api_secret,
        base_url=base_url,
        logger=logger,
    )
    service = OrderService(client)

    try:
        order_request = service.build_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        print(service.summarize(order_request))
        print()
        result = service.execute(order_request)
        print(format_order_result(result))
        print("\nOrder placed successfully.")
        return 0
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 2
    except BinanceBotError as exc:
        logger.exception("Order failed: %s", exc)
        print(f"Order failed: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.exception("Unexpected failure: %s", exc)
        print(f"Unexpected failure: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
