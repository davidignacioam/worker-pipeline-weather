from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from pipeline.load import insert_weather_data_batch


@pytest.mark.integration
def test_batch_counts_across_pages_and_ignores_duplicates(db_connection):
    station = {
        "station_id": "TEST1", "station_name": "Test Station",
        "station_timezone": "UTC", "latitude": 36.63359, "longitude": -121.69699,
    }
    rows = [
        {
            "observation_timestamp": datetime(2024, 10, 25, 11, 50) + timedelta(minutes=i),
            "temperature": Decimal("9.26"), "wind_speed": Decimal("2.12"),
            "humidity": None,
        }
        for i in range(501)
    ]
    assert insert_weather_data_batch(db_connection, station, rows) == 501
    assert insert_weather_data_batch(db_connection, station, rows) == 0
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*), MIN(temperature), COUNT(humidity) FROM weather_data")
        assert cursor.fetchone() == (501, Decimal("9.26"), 0)
