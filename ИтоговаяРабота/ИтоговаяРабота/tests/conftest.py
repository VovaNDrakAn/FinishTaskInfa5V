"""
Общие фикстуры для тестов.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from pathlib import Path
from src.models import ConversionRequest, RatePoint, RateHistory, OperationRecord


@pytest.fixture
def temp_data_dir(tmp_path):
    """
    Фикстура с yield. 
    Создает временную папку для тестов, а после теста очищает её (через финализатор).
    """
    data_dir = tmp_path / "test_data"
    data_dir.mkdir()
    
    yield data_dir  # <--- Вот он, yield для передачи значения в тест
    
    # Этот код выполнится ПОСЛЕ окончания теста
    # (tmp_path сам удаляется pytest-ом, но мы можем добавить свою логику очистки)
    pass


@pytest.fixture
def valid_conversion_request():
    """Возвращает валидный запрос на конвертацию."""
    return ConversionRequest(amount=100.0, from_currency="USD", to_currency="EUR")


@pytest.fixture
def sample_rate_history():
    """Возвращает тестовую историю курса."""
    points = [
        RatePoint(date="2023-01-01", rate=0.90),
        RatePoint(date="2023-01-02", rate=0.92),
        RatePoint(date="2023-01-03", rate=0.88),
    ]
    return RateHistory(base="USD", quote="EUR", points=points)


@pytest.fixture
def sample_operation_record():
    """Возвращает тестовую запись операции."""
    return OperationRecord(
        date="2023-01-01 12:00:00",
        amount=100.0,
        from_currency="USD",
        to_currency="EUR",
        rate=0.92,
        result=92.0,
        comment="Тест"
    )