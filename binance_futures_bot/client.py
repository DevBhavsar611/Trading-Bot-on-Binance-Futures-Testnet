"""Binance Futures testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import requests
from requests import Response, Session
from requests.exceptions import RequestException

from .exceptions import BinanceAPIError, NetworkError

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"
DEFAULT_TIMEOUT = 10


@dataclass(slots=True)
class APIResult:
    """Normalized order response fields used by the CLI."""

    order_id: int | None
    status: str | None
    executed_qty: str | None
    avg_price: str | None
    raw: dict[str, Any]


class BinanceFuturesClient:
    """Low-level HTTP client for Binance Futures USDT-M testnet."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
        session: Session | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.logger = logger or logging.getLogger("binance_futures_bot")
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def place_order(self, params: dict[str, Any]) -> APIResult:
        """Place a signed order on Binance Futures."""

        response_data = self._request("POST", "/fapi/v1/order", params=params, signed=True)
        return APIResult(
            order_id=response_data.get("orderId"),
            status=response_data.get("status"),
            executed_qty=response_data.get("executedQty"),
            avg_price=response_data.get("avgPrice") or response_data.get("avgFillPrice"),
            raw=response_data,
        )

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        query_params = dict(params or {})
        if signed:
            query_params["timestamp"] = int(time.time() * 1000)
            query_params.setdefault("recvWindow", 5000)
            query_params["signature"] = self._sign(query_params)

        url = f"{self.base_url}{path}"
        safe_params = {key: value for key, value in query_params.items() if key != "signature"}
        self.logger.info("API request: %s %s params=%s", method, path, safe_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=query_params,
                timeout=self.timeout,
            )
        except RequestException as exc:
            self.logger.exception("Network error during Binance request: %s", exc)
            raise NetworkError(f"Network failure while calling Binance: {exc}") from exc

        self.logger.info("API response: %s %s status=%s body=%s", method, path, response.status_code, response.text)

        return self._parse_response(response)

    def _parse_response(self, response: Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError:
            payload = {"message": response.text}

        if response.ok:
            if isinstance(payload, dict):
                return payload
            raise BinanceAPIError("Unexpected non-object response from Binance.", response.status_code)

        message = payload.get("msg") if isinstance(payload, dict) else response.text
        error_code = payload.get("code") if isinstance(payload, dict) else None
        detail = f"Binance API error"
        if error_code is not None:
            detail += f" ({error_code})"
        if message:
            detail += f": {message}"
        raise BinanceAPIError(detail, response.status_code)

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature


def load_credentials_from_env() -> tuple[str, str, str]:
    """Load API credentials and base URL from environment variables."""

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    base_url = os.getenv("BINANCE_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
    return api_key, api_secret, base_url
