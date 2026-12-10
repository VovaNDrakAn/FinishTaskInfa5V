"""
Контроллер приложения (MVC/MVP паттерн).

Связывает бизнес-логику (src/) с графическим интерфейсом (gui/).
Окна не обращаются к API или файлам напрямую — только через контроллер.
"""

from pathlib import Path
from typing import Optional

from src.currency_service import CurrencyService
from src.exceptions import AppError
from src.models import ConversionResult, OperationRecord, RateHistory


class AppController:
    """Посредник между GUI и бизнес-логикой."""

    def __init__(self, service: CurrencyService):
        self.service = service

    def get_currencies(self) -> dict[str, str]:
        """Возвращает доступные валюты (вызывается при старте окна)."""
        return self.service.get_available_currencies()

    def convert(self, amount_str: str, from_cur: str, to_cur: str, comment: str = "") -> tuple[bool, str | ConversionResult]:
        """
        Конвертирует валюту. 
        Возвращает кортеж (успех, результат_или_сообщение_об_ошибке).
        Такой формат удобен для GUI: не нужно оборачивать каждый вызов в try/except.
        """
        try:
            # Пытаемся преобразовать строку в число (защита от пустого ввода)
            try:
                amount = float(amount_str.replace(",", "."))
            except ValueError:
                return False, "Сумма должна быть числом."
            
            if amount <= 0:
                return False, "Сумма должна быть больше нуля."

            result = self.service.convert(amount, from_cur, to_cur, comment)
            return True, result
        except AppError as e:
            # Ловим все наши бизнес-ошибки (ValidationError, APIError, NetworkError)
            return False, str(e)
        except Exception as e:
            # Защита от непредвиденных ошибок, чтобы приложение не упало
            return False, f"Непредвиденная ошибка: {e}"

    def get_rate_history(self, base: str, quote: str, days: int) -> tuple[bool, str | RateHistory]:
        """Получает историю курса для графика."""
        try:
            history = self.service.get_history(base, quote, days)
            if history.is_empty():
                return False, "Нет данных за выбранный период."
            return True, history
        except AppError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Ошибка при получении истории: {e}"

    def get_statistics(self, history: RateHistory) -> dict[str, float]:
        """Считает статистику по истории (мин/макс/среднее/волатильность)."""
        return self.service.calculate_statistics(history)

    def get_operations(self, currency: Optional[str] = None, days: Optional[int] = None) -> list[OperationRecord]:
        """Возвращает отфильтрованные операции для журнала."""
        return self.service.get_operations(currency, days)

    def export_csv(self, path: Path) -> tuple[bool, str]:
        """Экспорт в CSV. Возвращает (успех, сообщение)."""
        try:
            self.service.repo.export_csv(path)
            return True, f"Успешно экспортировано в {path.name}"
        except AppError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Ошибка экспорта: {e}"