import logging
from contextlib import closing

from psycopg2.extras import execute_values

from config.config import SERVICE
from config.database import CREATE_TABLE_SQL, INSERT_QUERY, get_db_connection

logger = logging.getLogger(SERVICE)


def insert_weather_data_batch(conn, station_data, observations):
    """Initialize and load atomically; return inserts across all batch pages."""
    rows = [
        (
            station_data["station_id"], station_data["station_name"],
            station_data["station_timezone"], station_data["latitude"], station_data["longitude"],
            obs["observation_timestamp"], obs["temperature"], obs["wind_speed"], obs["humidity"],
        )
        for obs in observations
    ]
    with conn, conn.cursor() as cursor:
        cursor.execute(CREATE_TABLE_SQL)
        inserted = len(execute_values(cursor, INSERT_QUERY, rows, page_size=500, fetch=True)) if rows else 0
    logger.info("Station %s: %d inserted; %d already present", station_data["station_id"], inserted, len(rows) - inserted)
    return inserted


def load_data(station_data, observations):
    with closing(get_db_connection()) as conn:
        return insert_weather_data_batch(conn, station_data, observations)
