# Курсовой Конвертер

Приложение переводит суммы из одной валюты в другую, строит график курса за выбранный период и сохраняет операции в журнал. Для получения курсов из Frankfurter нужен интернет.

## Запуск

В PowerShell из корня репозитория выполните команды для Python 3.14 с Tkinter.

```powershell
cd .\ИтоговаяРабота\ИтоговаяРабота
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Скриншоты

### Конвертер

![Конвертер валют](ИтоговаяРабота/screenshots/converter.png)

### История курса

![График курса за выбранный период](ИтоговаяРабота/screenshots/history.png)

### Журнал операций

![Журнал операций](ИтоговаяРабота/screenshots/log.png)

## Тесты и покрытие

В папке с `main.py` выполните команду

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Все 25 тестов прошли на Python 3.14.11. По настройкам `pytest.ini` отчёт охватывает только пакет `src`.

| Модуль | Исполняемых строк | Не покрыто | Покрытие |
|---|---:|---:|---:|
| `api_client.py` | 62 | 9 | 85% |
| `currency_service.py` | 38 | 9 | 76% |
| `exceptions.py` | 10 | 0 | 100% |
| `models.py` | 31 | 0 | 100% |
| `operation_repository.py` | 67 | 13 | 81% |
| **Итого** | **208** | **31** | **85%** |
