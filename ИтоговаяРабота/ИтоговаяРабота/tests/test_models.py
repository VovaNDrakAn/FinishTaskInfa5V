"""
Тесты моделей данных (Pydantic).
"""

import pytest
from pydantic import ValidationError as PydanticValidationError
from src.models import ConversionRequest


# Тесты с параметризацией для проверки суммы
@pytest.mark.parametrize("amount, expected_valid", [
    (100.0, True),    # обычное число
    (0.5, True),      # дробное
    (0.01, True),     # минимальное
    (0, False),       # ноль (должно упасть, gt=0)
    (-10.0, False),   # отрицательное
])
def test_conversion_request_amount(amount, expected_valid):
    """Параметризованный тест валидации суммы."""
    if expected_valid:
        req = ConversionRequest(amount=amount, from_currency="USD", to_currency="EUR")
        assert req.amount == amount
    else:
        with pytest.raises(PydanticValidationError):
            ConversionRequest(amount=amount, from_currency="USD", to_currency="EUR")


def test_conversion_request_valid():
    """Успешное создание запроса и приведение к верхнему регистру."""
    req = ConversionRequest(amount=10.0, from_currency="usd", to_currency="eur")
    assert req.from_currency == "USD"
    assert req.to_currency == "EUR"


def test_conversion_request_same_currency():
    """Валюты не должны совпадать."""
    with pytest.raises(PydanticValidationError):
        ConversionRequest(amount=10.0, from_currency="USD", to_currency="USD")


@pytest.mark.parametrize("bad_currency", ["US", "USDT", "U$D", "123"])
def test_conversion_request_invalid_currency_format(bad_currency):
    """Проверка формата валюты (3 буквы)."""
    with pytest.raises(PydanticValidationError):
        ConversionRequest(amount=10.0, from_currency=bad_currency, to_currency="EUR")