import logging
import math
from datetime import datetime, timezone

from config.config import SERVICE

logger = logging.getLogger(SERVICE)


def transform_station_data(station_data):
    props = station_data["properties"]
    lon, lat = station_data["geometry"]["coordinates"][:2]
    station_id = props["stationIdentifier"]
    if not isinstance(station_id, str) or not station_id.strip():
        raise ValueError("The station payload has no valid station identifier")
    return {
        "station_id": station_id.strip().upper(),
        "station_name": props.get("name"),
        "station_timezone": props.get("timeZone"),
        "latitude": lat,
        "longitude": lon,
    }


def _measurement(properties, key):
    item = properties.get(key)
    value = item.get("value") if isinstance(item, dict) else None
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
        return round(value, 2)
    return None


def transform_observation(observation):
    props = observation["properties"]
    timestamp = datetime.fromisoformat(props["timestamp"])
    if timestamp.tzinfo is None:
        raise ValueError("Observation timestamp has no time zone")
    return {
        # Preserve the existing TIMESTAMP column; all values represent UTC.
        "observation_timestamp": timestamp.astimezone(timezone.utc).replace(tzinfo=None),
        "temperature": _measurement(props, "temperature"),
        "wind_speed": _measurement(props, "windSpeed"),
        "humidity": _measurement(props, "relativeHumidity"),
    }


def transform_data(station_data, observations):
    station = transform_station_data(station_data)
    records = []
    for observation in observations:
        try:
            records.append(transform_observation(observation))
        except (KeyError, TypeError, AttributeError, ValueError, OverflowError) as exc:
            logger.warning("Skipped observation with invalid timestamp or structure: %s", exc)
    if observations and not records:
        raise ValueError("No observations could be transformed")
    return station, records
