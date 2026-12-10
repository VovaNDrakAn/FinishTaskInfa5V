"""
Pydantic-модели приложения.

Валидация всех данных, проходящих через бизнес-логику:
- запрос на конвертацию,
- результат конвертации,
- точки временного ряда,
- запись журнала операций.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# Допустимые коды валют: ровно 3 заглавные латинские буквы
CURRENCY_PATTERN = r"^[A-Z]{3}$"


class ConversionRequest(BaseModel):
    """Запрос на конвертацию. Валидируется до обращения к API."""

    amount: float = Field(gt=0, description="Сумма для конвертации, > 0")
    from_currency: str = Field(
        min_length=3, max_length=3, description="Валюта-источник, ISO 4217"
    )
    to_currency: str = Field(
        min_length=3, max_length=3, description="Валюта-назначение, ISO 4217"
    )

    @field_validator("from_currency", "to_currency")
    @classmethod
    def validate_currency_code(cls, value: str) -> str:
        """Приводим к верхнему регистру и проверяем формат ISO 4217."""
        value = value.upper()
        import re
        if not re.match(CURRENCY_PATTERN, value):
            raise ValueError(
                f"Некорректный код валюты: {value!r}. Ожидается 3 латинские буквы."
            )
        return value

    @field_validator("to_currency")
    @classmethod
    def validate_different_currencies(cls, value: str, info) -> str:
        """Источник и назначение не должны совпадать."""
        from_cur = info.data.get("from_currency")
        if from_cur and value == from_cur:
            raise ValueError("Валюты-источник и назначение совпадают.")
        return value


class ConversionResult(BaseModel):
    """Результат успешной конвертации."""

    amount: float
    from_currency: str
    to_currency: str
    rate: float
    converted_amount: float
    timestamp: datetime
    comment: Optional[str] = None


class RatePoint(BaseModel):
    """Одна точка временного ряда: дата + курс."""

    date: str
    rate: float


class RateHistory(BaseModel):
    """Временной ряд курса для пары валют."""

    base: str
    quote: str
    points: list[RatePoint]

    def is_empty(self) -> bool:
        return len(self.points) == 0


class OperationRecord(BaseModel):
    """Запись журнала операций (для Окна 3 и CSV-экспорта)."""

    date: str
    amount: float
    from_currency: str
    to_currency: str
    rate: float
    result: float
    comment: str = ""