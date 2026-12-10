from datetime import datetime

import pytest

from pipeline.transform import transform_observation


def test_offset_normalizes_to_utc_and_missing_is_not_zero():
    result = transform_observation({"properties": {
        "timestamp": "2024-10-25T08:50:00-03:00",
        "temperature": {"value": 0},
        "windSpeed": None,
    }})
    assert result["observation_timestamp"] == datetime(2024, 10, 25, 11, 50)
    assert result["temperature"] == 0
    assert result["wind_speed"] is None
    assert result["humidity"] is None


def test_timestamp_requires_timezone():
    with pytest.raises(ValueError, match="time zone"):
        transform_observation({"properties": {"timestamp": "2024-10-25T11:50:00"}})
