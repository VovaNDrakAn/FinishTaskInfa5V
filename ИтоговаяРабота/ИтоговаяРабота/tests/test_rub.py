import pytest
from unittest.mock import patch

from src.api_client import FrankfurterClient
from src.exceptions import APIError


@pytest.mark.parametrize("data", [{"USD": "US Dollar"}, [{"iso_code": "USD", "name": "US Dollar"}]])
def test_rub_in_currency_list(data):
    with patch.object(FrankfurterClient, "_make_request", return_value=data):
        assert "RUB" in FrankfurterClient().get_available_currencies()


@pytest.mark.parametrize("base,quote,rate", [("USD", "RUB", 80), ("RUB", "USD", 0.0125)])
@patch("src.api_client.requests.get")
def test_rub_rates(get, base, quote, rate):
    client = FrankfurterClient()
    get.return_value.json.return_value = [
        {"date": "2026-01-02", "base": base, "quote": quote, "rate": rate}
    ]
    assert client.get_latest_rate(base, quote) == rate
    assert get.call_args.args[0].endswith("/v2/rates")
    assert get.call_args.kwargs["params"] == {"base": base, "quotes": quote}
    history = client.get_time_series(base, quote, 30)
    assert history.points[0].rate == rate
    assert {"from", "to"} <= get.call_args.kwargs["params"].keys()


@pytest.mark.parametrize("rows", [[], [{}]])
def test_missing_rub_rate(rows):
    with patch.object(FrankfurterClient, "_make_request", return_value=rows):
        with pytest.raises(APIError):
            FrankfurterClient().get_latest_rate("USD", "RUB")
