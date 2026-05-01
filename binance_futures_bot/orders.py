"""Order orchestration and response formatting."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .client import APIResult, BinanceFuturesClient
from .exceptions import ValidationError
from .validators import (
    format_decimal,
    require_price,
    require_stop_price,
    validate_order_type,
    validate_positive_decimal,
    validate_side,
    validate_symbol,
)


@dataclass(slots=True)
class OrderRequest:
    """Validated order request supplied by the CLI."""

    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None
    stop_price: str | None = None


class OrderService:
    """Higher-level order logic over the REST client."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def build_request(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        stop_price: str | None = None,
    ) -> OrderRequest:
        normalized_symbol = validate_symbol(symbol)
        normalized_side = validate_side(side)
        normalized_order_type = validate_order_type(order_type)
        normalized_quantity = validate_positive_decimal(quantity, "Quantity")

        normalized_price = None
        if require_price(normalized_order_type):
            if price is None:
                raise ValidationError(f"Price is required for {normalized_order_type} orders.")
            normalized_price = validate_positive_decimal(price, "Price")
        elif price is not None:
            normalized_price = validate_positive_decimal(price, "Price")

        normalized_stop_price = None
        if require_stop_price(normalized_order_type):
            if stop_price is None:
                raise ValidationError("Stop price is required for STOP_LIMIT orders.")
            normalized_stop_price = validate_positive_decimal(stop_price, "Stop price")
        elif stop_price is not None:
            normalized_stop_price = validate_positive_decimal(stop_price, "Stop price")

        return OrderRequest(
            symbol=normalized_symbol,
            side=normalized_side,
            order_type=normalized_order_type,
            quantity=normalized_quantity,
            price=normalized_price,
            stop_price=normalized_stop_price,
        )

    def summarize(self, order_request: OrderRequest) -> str:
        lines = [
            "Order summary:",
            f"  Symbol: {order_request.symbol}",
            f"  Side: {order_request.side}",
            f"  Type: {order_request.order_type}",
            f"  Quantity: {order_request.quantity}",
        ]
        if order_request.price is not None:
            lines.append(f"  Price: {order_request.price}")
        if order_request.stop_price is not None:
            lines.append(f"  Stop Price: {order_request.stop_price}")
        return "\n".join(lines)

    def execute(self, order_request: OrderRequest) -> APIResult:
        params: dict[str, Any] = {
            "symbol": order_request.symbol,
            "side": order_request.side,
            "type": self._map_order_type(order_request.order_type),
            "quantity": order_request.quantity,
        }

        if order_request.price is not None:
            params["price"] = order_request.price
        if order_request.stop_price is not None:
            params["stopPrice"] = order_request.stop_price
        if order_request.order_type in {"LIMIT", "STOP_LIMIT"}:
            params["timeInForce"] = "GTC"

        return self.client.place_order(params)

    def _map_order_type(self, order_type: str) -> str:
        if order_type == "STOP_LIMIT":
            return "STOP"
        return order_type


def format_order_result(result: APIResult) -> str:
    """Format the important response fields for CLI output."""

    lines = [
        "Order response:",
        f"  orderId: {result.order_id}",
        f"  status: {result.status}",
        f"  executedQty: {result.executed_qty}",
        f"  avgPrice: {result.avg_price}",
    ]
    return "\n".join(lines)
