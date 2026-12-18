from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ValidationDetail(BaseModel):
    row: int | None = None
    field: str
    reason: str


class ApiErrorResponse(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: int
    code: str
    message: str
    path: str | None = None
    details: list[ValidationDetail] = Field(default_factory=list)


class AppException(Exception):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: list[ValidationDetail] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details or []


class CsvValidationError(AppException):
    def __init__(self, message: str, details: list[ValidationDetail]) -> None:
        super().__init__(400, "CSV_VALIDATION_FAILED", message, details)


class NotFoundError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(404, "NOT_FOUND", message)


class ForbiddenError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(403, "FORBIDDEN", message)


class BadRequestError(AppException):
    def __init__(self, message: str, code: str = "BAD_REQUEST") -> None:
        super().__init__(400, code, message)


def to_error_payload(exc: AppException, path: str) -> dict[str, Any]:
    return ApiErrorResponse(
        status=exc.status_code,
        code=exc.code,
        message=exc.message,
        path=path,
        details=exc.details,
    ).model_dump(mode="json")
