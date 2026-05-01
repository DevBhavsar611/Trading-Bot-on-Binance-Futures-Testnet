"""Custom exceptions for the trading bot."""


class BinanceBotError(Exception):
    """Base class for all bot errors."""


class ValidationError(BinanceBotError):
    """Raised when user input fails validation."""


class BinanceAPIError(BinanceBotError):
    """Raised when Binance returns an error response."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class NetworkError(BinanceBotError):
    """Raised when a network request fails."""
