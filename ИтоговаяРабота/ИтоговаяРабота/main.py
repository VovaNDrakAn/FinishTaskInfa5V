"""
Точка входа в приложение «Курсовой Конвертер».
"""

import sys
from pathlib import Path

# Убедимся, что корень проекта в sys.path (чтобы работали импорты src и gui)
sys.path.insert(0, str(Path(__file__).parent))

from src.api_client import FrankfurterClient
from src.currency_service import CurrencyService
from src.operation_repository import OperationRepository
from gui.controller import AppController
from gui.main_window import MainWindow


def main():
    # 1. Инициализация слоя данных (бизнес-логика)
    data_dir = Path(__file__).parent / "data"
    repository = OperationRepository(data_dir)
    api_client = FrankfurterClient()
    service = CurrencyService(api_client, repository)

    # 2. Инициализация контроллера
    controller = AppController(service)

    # 3. Запуск GUI
    app = MainWindow(controller)
    app.mainloop()


if __name__ == "__main__":
    main()