import os

SERVICE = "worker-pipeline-weather"

API_BASE_URL = os.getenv("API_BASE_URL", "https://api.weather.gov").rstrip("/")
API_RETRIES = 3
API_TIMEOUT = 10
API_BACKOFF_FACTOR = 2
NWS_USER_AGENT = os.getenv("NWS_USER_AGENT") or "worker-pipeline-weather/1.0"
WEATHER_STATION_ID = os.getenv("WEATHER_STATION_ID", "KSEA")

POSTGRESQL_SERVER = os.getenv("POSTGRESQL_SERVER", "127.0.0.1")
POSTGRESQL_DATABASE = os.getenv("POSTGRESQL_DATABASE", "weather")
POSTGRESQL_USER = os.getenv("POSTGRESQL_USER", "weather")
POSTGRESQL_PASSWORD = os.getenv("POSTGRESQL_PASSWORD")
POSTGRESQL_PORT = os.getenv("POSTGRESQL_PORT", "5432")
