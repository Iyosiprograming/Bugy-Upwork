from typing import Any


class AppError(Exception):
    def __init__(
        self,
        message: str,
        status_code: int = 400,
        code: str = "bad_request",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details or {}


class NotFoundError(AppError):
    def __init__(self, message: str = "Resource not found", code: str = "not_found") -> None:
        super().__init__(message=message, status_code=404, code=code)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Authentication required", code: str = "unauthorized") -> None:
        super().__init__(message=message, status_code=401, code=code)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Access denied", code: str = "forbidden") -> None:
        super().__init__(message=message, status_code=403, code=code)


class ConflictError(AppError):
    def __init__(self, message: str, code: str = "conflict", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=409, code=code, details=details)


class ValidationDomainError(AppError):
    def __init__(self, message: str, code: str = "validation_error", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=422, code=code, details=details)


class InsufficientStockError(ConflictError):
    def __init__(self, sku: str, available: int, requested: int) -> None:
        super().__init__(
            message=f"Insufficient stock for SKU {sku}: requested {requested}, available {available}",
            code="insufficient_stock",
            details={"sku": sku, "available": available, "requested": requested},
        )


class InvalidStateTransitionError(ConflictError):
    def __init__(self, entity: str, current_state: str, target_state: str) -> None:
        super().__init__(
            message=f"Cannot transition {entity} from '{current_state}' to '{target_state}'",
            code="invalid_state_transition",
            details={"entity": entity, "current_state": current_state, "target_state": target_state},
        )


class PaymentFailedError(AppError):
    def __init__(self, message: str = "Payment failed", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=402, code="payment_failed", details=details)


class RateLimitExceededError(AppError):
    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__(
            message="Too many requests. Please try again shortly.",
            status_code=429,
            code="rate_limit_exceeded",
            details={"retry_after_seconds": retry_after_seconds},
        )
