import json
import os
import subprocess
import sys
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest
from psycopg2 import sql

from config.database import get_db_connection

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.integration
def test_cli_twice_with_paginated_synthetic_weather(db_schema):
    def observation(timestamp, temperature):
        return {"properties": {"timestamp": timestamp, "temperature": {"value": temperature}}}

    class FixtureAPI(BaseHTTPRequestHandler):
        def do_GET(self):
            payload = {
                "/stations/TEST1": {
                    "properties": {"stationIdentifier": "TEST1", "name": "Synthetic station", "timeZone": "UTC"},
                    "geometry": {"coordinates": [-122.3, 47.4]},
                },
                "/stations/TEST1/observations": {
                    "features": [observation("2024-10-25T11:50:00Z", 8)],
                    "pagination": {"next": "/stations/TEST1/observations?page=2"},
                },
                "/stations/TEST1/observations?page=2": {
                    "features": [
                        observation("2024-10-25T08:50:00-03:00", 8),
                        observation("2024-10-25T12:00:00Z", None),
                    ],
                },
            }.get(self.path)
            if payload is None or not self.headers.get("User-Agent"):
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/geo+json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), FixtureAPI) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        env = {
            **os.environ,
            "API_BASE_URL": f"http://127.0.0.1:{server.server_port}",
            "PGOPTIONS": f"-c search_path={db_schema}",
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
        }

        def read_counts():
            with closing(get_db_connection()) as conn, conn.cursor() as cursor:
                cursor.execute(sql.SQL("SELECT COUNT(*), COUNT(temperature) FROM {}.weather_data").format(
                    sql.Identifier(db_schema),
                ))
                return cursor.fetchone()

        try:
            for expected_inserted in (2, 0):
                result = subprocess.run(
                    [sys.executable, "src/main.py", "--station", "TEST1"],
                    cwd=ROOT, env=env, capture_output=True, text=True, timeout=30,
                )
                assert result.returncode == 0, result.stderr
                assert f"{expected_inserted} inserted" in result.stderr
                assert read_counts() == (2, 1)
                print(f"Synthetic CLI run: inserted={expected_inserted}, total=2, missing temperature=1")
        finally:
            server.shutdown()
            thread.join()
