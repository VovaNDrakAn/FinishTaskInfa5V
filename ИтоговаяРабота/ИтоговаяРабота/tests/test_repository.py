"""
Тесты репозитория (JSON и CSV).
"""

import csv
from src.operation_repository import OperationRepository
from src.models import OperationRecord


def test_repository_save_and_load(temp_data_dir, sample_operation_record):
    """Тест сохранения записи в JSON и загрузки обратно."""
    # 1. Создаем репозиторий (он пустой)
    repo1 = OperationRepository(temp_data_dir)
    assert len(repo1.get_all()) == 0
    
    # 2. Добавляем запись (она уйдет в память и запишется в файл)
    repo1.add(sample_operation_record)
    assert len(repo1.get_all()) == 1
    
    # 3. Создаем НОВЫЙ репозиторий (он должен прочитать данные из JSON-файла)
    repo2 = OperationRepository(temp_data_dir)
    records = repo2.get_all()
    
    assert len(records) == 1
    assert records[0].amount == 100.0
    assert records[0].from_currency == "USD"


def test_repository_export_csv(temp_data_dir, sample_operation_record):
    """Тест экспорта в CSV (проверка кодировки и заголовков)."""
    repo = OperationRepository(temp_data_dir)
    repo.add(sample_operation_record)
    
    csv_path = temp_data_dir / "export.csv"
    repo.export_csv(csv_path)
    
    assert csv_path.exists()
    
    # Читаем файл и проверяем содержимое
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = list(csv.reader(f, delimiter=";"))
        
        # Первая строка — заголовки
        assert "Дата" in reader[0]
        assert "Сумма" in reader[0]
        # Вторая строка — наши данные
        assert reader[1][1] == "100.0" 


def test_repository_filter(temp_data_dir):
    """Тест фильтрации по валюте и периоду."""
    from src.models import OperationRecord
    
    repo = OperationRepository(temp_data_dir)
    
    # Создаем две записи с разными валютами и датами
    rec1 = OperationRecord(
        date="2023-01-01 10:00:00", amount=100, from_currency="USD", to_currency="EUR", rate=0.9, result=90.0
    )
    rec2 = OperationRecord(
        date="2024-01-01 10:00:00", amount=200, from_currency="GBP", to_currency="USD", rate=1.2, result=240.0
    )
    
    repo.add(rec1)
    repo.add(rec2)
    
    # Фильтр по валюте
    res_usd = repo.filter(currency="USD")
    assert len(res_usd) == 2  # Обе записи содержат USD (в from или to)
    
    res_gbp = repo.filter(currency="GBP")
    assert len(res_gbp) == 1
    assert res_gbp[0].amount == 200
    
    # Фильтр по дате
    from datetime import datetime, timedelta
    from src.models import OperationRecord
    
    # Создадим запись, которая была 10 дней назад
    past_date = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S")
    rec_past = OperationRecord(
        date=past_date, amount=50, from_currency="JPY", to_currency="USD", rate=0.006, result=0.3
    )
    repo.add(rec_past)
    
    # Ищем за последние 5 дней. Записи 2023/2024 и запись 10-дневной давности туда не попадут.
    res_recent = repo.filter(days=5)
    
    # В нашем тесте нет записей за последние 5 дней, поэтому ожидаем 0
    assert len(res_recent) == 0
    
    # А если поищем за последние 15 дней, то должна попасть только rec_past
    res_15days = repo.filter(days=15)
    assert len(res_15days) == 1
    assert res_15days[0].from_currency == "JPY"