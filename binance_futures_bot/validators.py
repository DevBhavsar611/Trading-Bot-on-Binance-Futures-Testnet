"""Input validation helpers for the CLI and order layer."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    if not symbol:
        raise ValidationError("Symbol is required.")

    normalized = symbol.strip().upper()
    if not normalized.isalnum() or len(normalized) < 6:
        raise ValidationError("Symbol must be a valid Binance futures symbol, for example BTCUSDT.")
    return normalized


def validate_side(side: str) -> str:
    if not side:
        raise ValidationError("Side is required.")

    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return normalized


def validate_order_type(order_type: str) -> str:
    if not order_type:
        raise ValidationError("Order type is required.")

    normalized = order_type.strip().upper().replace("-", "_")
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET, LIMIT, or STOP_LIMIT.")
    return normalized


def validate_positive_decimal(value: str, field_name: str) -> str:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a number.") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return format_decimal(decimal_value)


def require_price(order_type: str) -> bool:
    return order_type in {"LIMIT", "STOP_LIMIT"}


def require_stop_price(order_type: str) -> bool:
    return order_type == "STOP_LIMIT"


def format_decimal(value: Decimal) -> str:
    normalized = value.normalize()
    text = format(normalized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"
