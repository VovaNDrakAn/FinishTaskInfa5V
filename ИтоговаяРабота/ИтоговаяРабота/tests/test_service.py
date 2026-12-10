"""
Тесты сервиса (конвертация и статистика).
"""

import pytest
from unittest.mock import MagicMock
from src.currency_service import CurrencyService
from src.models import RatePoint, RateHistory


def test_calculate_statistics(sample_rate_history):
    """Тест расчёта статистики (мин, макс, среднее, волатильность)."""
    # Создаем сервис с фиктивными зависимостями (клиент и репозиторий не нужны для этого теста)
    service = CurrencyService(client=MagicMock(), repo=MagicMock())
    
    stats = service.calculate_statistics(sample_rate_history)
    
    # Курсы в фикстуре: 0.90, 0.92, 0.88
    assert stats["min"] == 0.88
    assert stats["max"] == 0.92
    assert round(stats["avg"], 2) == 0.90
    assert stats["volatility"] > 0  # Стандартное отклонение должно быть больше нуля


def test_calculate_statistics_empty():
    """Тест статистики для пустой истории."""
    service = CurrencyService(client=MagicMock(), repo=MagicMock())
    empty_history = RateHistory(base="USD", quote="EUR", points=[])
    
    stats = service.calculate_statistics(empty_history)
    assert stats["min"] == 0.0
    assert stats["avg"] == 0.0


def test_service_convert_success():
    """Тест успешной конвертации (с моком API-клиента и репозитория)."""
    mock_client = MagicMock()
    mock_repo = MagicMock()
    
    # Настраиваем мок: API якобы возвращает курс 0.92
    mock_client.get_latest_rate.return_value = 0.92
    
    service = CurrencyService(client=mock_client, repo=mock_repo)
    
    # Вызываем конвертацию 100 USD -> EUR
    result = service.convert(amount=100.0, from_cur="USD", to_cur="EUR")
    
    # Проверяем результат
    assert result.rate == 0.92
    assert result.converted_amount == 92.0  # 100 * 0.92
    
    # Проверяем, что запись была добавлена в репозиторий
    mock_repo.add.assert_called_once()