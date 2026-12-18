"""
HTTP-клиент для работы с API Frankfurter.

Обеспечивает запросы:
- актуального курса,
- временного ряда (история),
- списка доступных валют.
"""

from datetime import datetime, timedelta
from typing import Any

import requests

from .exceptions import APIError, NetworkError
from .models import RateHistory, RatePoint

# Таймаут для всех запросов (чтобы GUI не зависал навсегда)
REQUEST_TIMEOUT = 10


class FrankfurterClient:
    """
    Клиент для API Frankfurter.
    Базовый URL вынесен в константу, чтобы легко менять при необходимости.
    """

    BASE_URL = "https://api.frankfurter.app"

    def _make_request(self, endpoint: str, params: dict[str, Any] | None = None, *, v2: bool = False) -> Any:
        """
        Внутренний метод для выполнения GET-запроса.
        Централизованно обрабатывает сетевые ошибки и HTTP-статусы.
        """
        host = "https://api.frankfurter.dev/v2" if v2 else self.BASE_URL
        url = f"{host}{endpoint}"
        try:
            # requests по умолчанию следует редиректам (301)
            response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise NetworkError("Превышено время ожидания ответа от сервера.")
        except requests.exceptions.ConnectionError:
            raise NetworkError("Нет соединения с интернетом или сервер недоступен.")
        except requests.exceptions.HTTPError as e:
            status = getattr(e.response, 'status_code', 'Unknown') if e.response else 'Unknown'
            reason = getattr(e.response, 'reason', str(e)) if e.response else str(e)
            raise APIError(f"Ошибка API: {status} - {reason}")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Ошибка сети: {e}")
        except ValueError:
            raise APIError("Сервер вернул некорректный JSON.")

    def get_available_currencies(self) -> dict[str, str]:
        """
        Возвращает словарь доступных валют в формате {код: название}.
        Поддерживает как v1-формат (dict), так и v2-формат (list).
        """
        data = self._make_request("/currencies")

        if isinstance(data, dict):
            data.setdefault("RUB", "Russian Ruble")
            return data
        elif isinstance(data, list):
            try:
                currencies = {item["iso_code"]: item["name"] for item in data}
                currencies.setdefault("RUB", "Russian Ruble")
                return currencies
            except (KeyError, TypeError):
                raise APIError("Неожиданный формат данных от API (ошибка в списке валют).")
        else:
            raise APIError("Неизвестный формат ответа API для списка валют.")

    def _rub_rates(self, base: str, quote: str, **dates: str) -> list[RatePoint]:
        """Для пар с рублём используем Frankfurter v2."""
        params = {"base": base, "quotes": quote, **dates}
        rows = self._make_request("/rates", params=params, v2=True)
        try:
            points = [
                RatePoint(date=row["date"], rate=float(row["rate"]))
                for row in rows
                if row["base"] == base and row["quote"] == quote
            ]
        except (KeyError, TypeError, ValueError):
            raise APIError("Ошибка при разборе курса рубля.")
        if not points:
            raise APIError(f"Курс для пары {base}/{quote} не найден.")
        return sorted(points, key=lambda point: point.date)

    def get_latest_rate(self, from_currency: str, to_currency: str) -> float:
        """
        Получает текущий курс для пары валют.
        Пример ответа: {"amount": 1.0, "base": "USD", "date": "...", "rates": {"EUR": 0.92}}
        """
        if "RUB" in (from_currency, to_currency):
            return self._rub_rates(from_currency, to_currency)[-1].rate

        data = self._make_request("/latest", params={"from": from_currency, "to": to_currency})
        
        try:
            rates = data.get("rates", {})
            if to_currency not in rates:
                raise KeyError
            return float(rates[to_currency])
        except KeyError:
            raise APIError(f"Курс для пары {from_currency}/{to_currency} не найден в ответе.")

    def get_time_series(self, base: str, quote: str, days: int) -> RateHistory:
        """
        Получает временной ряд курса за указанное количество дней.
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        if "RUB" in (base, quote):
            points = self._rub_rates(base, quote, **{"from": start_str, "to": end_str})
            return RateHistory(base=base, quote=quote, points=points)

        # Запрос вида: /2023-01-01..2023-01-31?from=USD&to=EUR
        endpoint = f"/{start_str}..{end_str}"
        data = self._make_request(endpoint, params={"from": base, "to": quote})

        try:
            rates_dict = data.get("rates", {})
            points = []
            # Сортируем даты по возрастанию (API обычно отдаёт так, но перестрахуемся)
            for date_str in sorted(rates_dict.keys()):
                rate_value = rates_dict[date_str].get(quote)
                if rate_value is not None:
                    points.append(RatePoint(date=date_str, rate=float(rate_value)))
            
            return RateHistory(base=base, quote=quote, points=points)
        except (ValueError, AttributeError):
            raise APIError("Ошибка при разборе временного ряда от API.")