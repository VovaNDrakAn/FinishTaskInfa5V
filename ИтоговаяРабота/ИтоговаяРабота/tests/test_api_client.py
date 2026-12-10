"""
Тесты API-клиента (с моками requests).
"""

import pytest
from unittest.mock import patch, MagicMock
from requests.exceptions import Timeout, ConnectionError, HTTPError
from src.api_client import FrankfurterClient
from src.exceptions import APIError, NetworkError


@pytest.fixture
def client():
    return FrankfurterClient()


@patch("src.api_client.requests.get")
def test_get_latest_rate_success(mock_get, client):
    """Тест успешного получения курса."""
    # Настраиваем мок ответа
    mock_response = MagicMock()
    mock_response.json.return_value = {"rates": {"EUR": 0.92}}
    mock_get.return_value = mock_response
    
    rate = client.get_latest_rate("USD", "EUR")
    assert rate == 0.92
    mock_get.assert_called_once()


@patch("src.api_client.requests.get")
def test_get_latest_rate_missing_currency(mock_get, client):
    """Тест: в ответе нет нужной валюты."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"rates": {"GBP": 0.80}}
    mock_get.return_value = mock_response
    
    with pytest.raises(APIError):
        client.get_latest_rate("USD", "EUR")


@patch("src.api_client.requests.get")
def test_make_request_timeout(mock_get, client):
    """Тест таймаута сети."""
    mock_get.side_effect = Timeout()
    
    with pytest.raises(NetworkError, match="Превышено время ожидания"):
        client.get_latest_rate("USD", "EUR")


@patch("src.api_client.requests.get")
def test_make_request_connection_error(mock_get, client):
    """Тест ошибки соединения."""
    mock_get.side_effect = ConnectionError()
    
    with pytest.raises(NetworkError, match="Нет соединения"):
        client.get_latest_rate("USD", "EUR")


@patch("src.api_client.requests.get")
def test_make_request_http_error(mock_get, client):
    """Тест HTTP-ошибки (например, 404)."""
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = HTTPError("404")
    mock_get.return_value = mock_response
    
    with pytest.raises(APIError):
        client.get_latest_rate("USD", "EUR")


@patch("src.api_client.requests.get")
def test_get_available_currencies_v1_format(mock_get, client):
    """Тест списка валют (формат dict - v1)."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"USD": "US Dollar", "EUR": "Euro"}
    mock_get.return_value = mock_response
    
    curr = client.get_available_currencies()
    assert curr["USD"] == "US Dollar"


@patch("src.api_client.requests.get")
def test_get_available_currencies_v2_format(mock_get, client):
    """Тест списка валют (формат list - v2)."""
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {"iso_code": "USD", "name": "US Dollar"}, 
        {"iso_code": "EUR", "name": "Euro"}
    ]
    mock_get.return_value = mock_response
    
    curr = client.get_available_currencies()
    assert curr["EUR"] == "Euro"


@patch("src.api_client.requests.get")
def test_get_time_series(mock_get, client):
    """Тест получения временного ряда."""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "rates": {
            "2023-01-01": {"EUR": 0.9},
            "2023-01-02": {"EUR": 0.91}
        }
    }
    mock_get.return_value = mock_response
    
    history = client.get_time_series("USD", "EUR", 30)
    assert len(history.points) == 2
    assert history.points[0].rate == 0.9