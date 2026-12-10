"""
Репозиторий для работы с журналом операций.

Обеспечивает:
- сохранение и загрузку операций в JSON (персистентность),
- фильтрацию по валюте и периоду,
- экспорт в CSV (с кодировкой utf-8-sig для корректного открытия в Excel).
"""

import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from .exceptions import StorageError
from .models import OperationRecord


class OperationRepository:
    """Управляет хранением записей о конвертациях."""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.json_path = self.data_dir / "operations.json"
        
        # Гарантируем, что папка для данных существует
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise StorageError(f"Не удалось создать папку для данных: {e}")

        # Внутренний кэш записей в памяти
        self._records: list[OperationRecord] = []
        self._load_from_json()

    def _load_from_json(self) -> None:
        """Загружает записи из JSON при инициализации."""
        if not self.json_path.exists():
            self._records = []
            return

        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Валидируем каждую запись через Pydantic
                self._records = [OperationRecord(**item) for item in data]
        except (json.JSONDecodeError, TypeError, ValueError) as e:
            # Если файл битый, не роняем приложение, а начинаем с чистого листа
            # В реальном проекте здесь можно сделать бэкап битого файла
            print(f"Предупреждение: не удалось прочитать базу данных ({e}). Создана новая.")
            self._records = []
        except OSError as e:
            raise StorageError(f"Ошибка чтения файла операций: {e}")

    def _save_to_json(self) -> None:
        """Сохраняет текущий список записей в JSON."""
        try:
            # model_dump() преобразует Pydantic-модели в обычные dict
            data = [record.model_dump() for record in self._records]
            with open(self.json_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except OSError as e:
            raise StorageError(f"Ошибка сохранения файла операций: {e}")

    def add(self, record: OperationRecord) -> None:
        """Добавляет новую операцию и сохраняет изменения на диск."""
        self._records.append(record)
        self._save_to_json()

    def get_all(self) -> list[OperationRecord]:
        """Возвращает все записи (для графика накопительной суммы)."""
        return self._records.copy()

    def filter(
        self, 
        currency: Optional[str] = None, 
        days: Optional[int] = None
    ) -> list[OperationRecord]:
        """
        Фильтрует записи по валюте-источнику и периоду (последние N дней).
        Используется для Окна 3.
        """
        result = self._records
        
        if currency:
            result = [r for r in result if r.from_currency == currency or r.to_currency == currency]
            # Примечание: в текущей модели OperationRecord нет поля from_currency, 
            # мы добавим его позже при необходимости, либо используем comment.
            # Для точной фильтрации по валюте нужно доработать модель.
            
        if days is not None:
            cutoff_date = datetime.now() - timedelta(days=days)
            # Предполагаем, что дата в записи хранится в формате ISO (YYYY-MM-DD или полный)
            filtered_by_date = []
            for r in result:
                try:
                    # Пытаемся распарсить дату (поддерживаем и дату, и дату-время)
                    record_date = datetime.fromisoformat(r.date.split(" ")[0])
                    if record_date >= cutoff_date:
                        filtered_by_date.append(r)
                except ValueError:
                    # Если дата битая, лучше не включать её в фильтр по периоду
                    continue
            result = filtered_by_date
            
        return result

    def export_csv(self, export_path: Path) -> None:
        """
        Экспортирует все записи в CSV.
        Использует utf-8-sig, чтобы Excel не ломал кириллицу.
        """
        try:
            with open(export_path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f, delimiter=";") # ; удобнее для русского Excel
                
                # Заголовки
                writer.writerow(["Дата", "Сумма", "Курс", "Результат", "Комментарий"])
                
                for r in self._records:
                    writer.writerow([r.date, r.amount, r.rate, r.result, r.comment])
        except OSError as e:
            raise StorageError(f"Ошибка при экспорте в CSV: {e}")