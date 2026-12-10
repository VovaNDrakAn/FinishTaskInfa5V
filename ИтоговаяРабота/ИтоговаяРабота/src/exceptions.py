"""
Иерархия исключений приложения.

Все исключения наследуются от AppError, чтобы в GUI можно было
ловить одним except AppError и показывать пользователю понятное сообщение.
"""


class AppError(Exception):
    """Базовое исключение приложения. Все наши ошибки — его потомки."""
    pass


class ValidationError(AppError):
    """Ошибка валидации пользовательского ввода или данных."""
    pass


class NetworkError(AppError):
    """Ошибка сети: таймаут, нет соединения, DNS и т.п."""
    pass


class APIError(AppError):
    """Ошибка на стороне API: некорректный ответ, HTTP-статус 4xx/5xx."""
    pass


class StorageError(AppError):
    """Ошибка чтения/записи локальных файлов (JSON/CSV)."""
    pass