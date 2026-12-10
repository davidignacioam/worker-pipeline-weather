"""Inspect recent weather observations from PostgreSQL."""
import argparse
from contextlib import closing

from config.database import get_db_connection

RECENT = """
    SELECT station_id, observation_timestamp, temperature, wind_speed, humidity
    FROM weather_data
    ORDER BY observation_timestamp DESC, station_id
    LIMIT 10
"""
SUMMARY = """
    WITH recent AS (
        SELECT station_id, temperature, wind_speed,
               LAG(wind_speed) OVER (
                   PARTITION BY station_id ORDER BY observation_timestamp
               ) AS prev_wind_speed
        FROM weather_data
        WHERE observation_timestamp >= (now() AT TIME ZONE 'UTC') - interval '7 days'
    )
    SELECT station_id, AVG(temperature), MAX(ABS(wind_speed - prev_wind_speed))
    FROM recent
    GROUP BY station_id
    ORDER BY station_id
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true", help="Show seven-day statistics per station")
    args = parser.parse_args()
    with closing(get_db_connection()) as conn, conn.cursor() as cursor:
        if args.summary:
            cursor.execute(SUMMARY)
            print("station_id | avg_temperature_7d | max_wind_speed_change_7d")
        else:
            cursor.execute(RECENT)
            print("station_id | timestamp (UTC) | temperature | wind_speed | humidity")
        for row in cursor:
            print(" | ".join("NULL" if value is None else str(value) for value in row))


if __name__ == "__main__":
    main()
