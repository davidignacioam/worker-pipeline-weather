# Weather Data Pipeline

Loads weather station observations from the US National Weather Service (NWS)
into PostgreSQL. It follows observation pages returned by NWS, preserves missing
measurements as SQL NULL, and stores timestamps in UTC. The key
`(station_id, observation_timestamp)` makes reruns safe: already-stored
observations are not duplicated or overwritten.

## Reproduce the demo from a clean checkout

Requirements: Docker with the Compose v2 plugin. The first run downloads images
and dependencies. The tests themselves do not use the live weather API.

```sh
docker compose run --build --rm test
```

The tests start the real Python CLI twice against a local HTTP fixture and a real
PostgreSQL database. The fixture contains two distinct synthetic observations,
one repeated with a different UTC offset, and one missing temperature. The test
checks that the first run inserts 2 rows, the second inserts 0, and the final
total remains 2. Each integration test uses a separate temporary schema.

## Load live weather

For live use, set a descriptive User-Agent with your own contact information,
as [requested by NWS](https://www.weather.gov/documentation/services-web-api):

```sh
export NWS_USER_AGENT='my-weather-demo (my-contact@example.com)'
docker compose run --build --rm app
docker compose run --rm app python src/queries.py
```

To see seven-day statistics by station, run `docker compose run --rm app python src/queries.py --summary`.

The default station is Seattle–Tacoma (`KSEA`). To pick another NWS station:

```sh
docker compose run --rm app python src/main.py --station KJFK
```

The first successful load initializes the schema. Live data availability and
retention depend on the station and NWS; this is not a guaranteed seven-day
backfill. No observations is a valid result. HTTP/API/database failures exit
nonzero. Later runs print exact inserted and duplicate counts.

PostgreSQL data persists in a Docker volume. To stop the demo without deleting its
data, run `docker compose down`. See [database configuration](database.md) for a
separate database. Without Docker, Python 3.11+ can run unit tests via
`python -m pip install -r src/requirements.txt` and `python -m pytest -q -m "not integration"`.
Use `WEATHER_TEST_DB=1` only against a disposable database to include integration tests.
