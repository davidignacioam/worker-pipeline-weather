from unittest.mock import patch

from pipeline.extract import get_observations, get_station_data


@patch("pipeline.extract.requests.get")
def test_get_station_data(mock_get):
    response = mock_get.return_value
    response.status_code = 200
    response.json.return_value = {"properties": {"stationIdentifier": "TEST1"}}
    assert get_station_data("TEST1")["properties"]["stationIdentifier"] == "TEST1"
    assert mock_get.call_args.kwargs["headers"]["User-Agent"]


@patch("pipeline.extract.requests.get")
def test_get_observations(mock_get):
    response = mock_get.return_value
    response.status_code = 200
    response.json.return_value = {"features": [{"properties": {"temperature": {"value": 20.5}}}]}
    assert get_observations("TEST1") == response.json.return_value["features"]
