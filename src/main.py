import argparse

from config.config import WEATHER_STATION_ID
from config.logger import configure_logging
from pipeline.extract import extract_data
from pipeline.load import load_data
from pipeline.transform import transform_data


def run_pipeline(station_id):
    station_data, observations = extract_data(station_id)
    station, records = transform_data(station_data, observations)
    return load_data(station, records)


def main():
    parser = argparse.ArgumentParser(description="Load NWS weather observations into PostgreSQL.")
    parser.add_argument("--station", default=WEATHER_STATION_ID, help="NWS station ID")
    args = parser.parse_args()
    configure_logging()
    run_pipeline(args.station)


if __name__ == "__main__":
    main()
