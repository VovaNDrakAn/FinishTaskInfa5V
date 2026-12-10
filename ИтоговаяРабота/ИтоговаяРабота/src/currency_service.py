"""
Сервис бизнес-логики.

Связывает API-клиент и репозиторий:
- выполняет конвертацию,
- сохраняет результаты в историю,
- рассчитывает статистику для графиков.
"""

import statistics
from datetime import datetime

from .api_client import FrankfurterClient
from .exceptions import APIError, ValidationError
from .models import (
    ConversionRequest,
    ConversionResult,
    OperationRecord,
    RateHistory,
)
from .operation_repository import OperationRepository


class CurrencyService:
    """Основной сервис для работы с валютами."""

    def __init__(self, client: FrankfurterClient, repo: OperationRepository):
        self.client = client
        self.repo = repo

    def get_available_currencies(self) -> dict[str, str]:
        """Возвращает список доступных валют (с fallback при ошибке сети)."""
        try:
            return self.client.get_available_currencies()
        except (APIError, Exception) as e:
            # Fallback: если API недоступен, возвращаем хотя бы базовые валюты,
            # чтобы интерфейс не остался пустым.
            print(f"Предупреждение: не удалось загрузить список валют ({e}). Используем базовый список.")
            return {
                "USD": "US Dollar",
                "EUR": "Euro",
                "RUB": "Russian Ruble",
            }

    def convert(self, amount: float, from_cur: str, to_cur: str, comment: str = "") -> ConversionResult:
        """
        Выполняет конвертацию, сохраняет операцию в историю и возвращает результат.
        Валидация входных данных происходит через Pydantic (ConversionRequest).
        """
        # 1. Валидация (Pydantic выбросит ValidationError при ошибке)
        try:
            request = ConversionRequest(
                amount=amount,
                from_currency=from_cur,
                to_currency=to_cur
            )
        except ValueError as e:
            # Pydantic v2 выбрасывает pydantic.ValidationError, который наследуется от ValueError
            raise ValidationError(f"Некорректные данные: {e}")

        # 2. Запрос курса к API
        rate = self.client.get_latest_rate(request.from_currency, request.to_currency)

        # 3. Расчёт
        converted_amount = round(request.amount * rate, 2)
        now = datetime.now()

        result = ConversionResult(
            amount=request.amount,
            from_currency=request.from_currency,
            to_currency=request.to_currency,
            rate=rate,
            converted_amount=converted_amount,
            timestamp=now,
            comment=comment
        )

        # 4. Сохранение в историю (журнал операций)
        record = OperationRecord(
            date=now.strftime("%Y-%m-%d %H:%M:%S"),
            amount=request.amount,
            from_currency=request.from_currency,
            to_currency=request.to_currency,
            rate=rate,
            result=converted_amount,
            comment=comment
        )
        self.repo.add(record)

        return result

    def get_history(self, base: str, quote: str, days: int) -> RateHistory:
        """Получает историю курса для графика."""
        return self.client.get_time_series(base, quote, days)

    def calculate_statistics(self, history: RateHistory) -> dict[str, float]:
        """
        Рассчитывает статистику для Окна 2.
        Возвращает словарь с min, max, avg, volatility (стандартное отклонение).
        """
        if history.is_empty():
            return {"min": 0.0, "max": 0.0, "avg": 0.0, "volatility": 0.0}

        rates = [point.rate for point in history.points]
        
        # Стандартное отклонение (волатильность) требует минимум 2 точки
        volatility = statistics.stdev(rates) if len(rates) > 1 else 0.0

        return {
            "min": min(rates),
            "max": max(rates),
            "avg": statistics.mean(rates),
            "volatility": volatility
        }

    def get_operations(self, currency: str | None = None, days: int | None = None) -> list[OperationRecord]:
        """Возвращает отфильтрованные операции для журнала."""
        return self.repo.filter(currency=currency, days=days)