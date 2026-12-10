import os
from contextlib import closing
from uuid import uuid4

import pytest
from psycopg2 import sql

from config.database import get_db_connection


@pytest.fixture
def db_schema():
    if os.getenv("WEATHER_TEST_DB") != "1":
        pytest.skip("Set WEATHER_TEST_DB=1 only for a disposable PostgreSQL database")
    schema = "weather_test_" + uuid4().hex
    with closing(get_db_connection()) as conn:
        with conn, conn.cursor() as cursor:
            cursor.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            yield schema
        finally:
            with conn, conn.cursor() as cursor:
                cursor.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


@pytest.fixture
def db_connection(db_schema):
    with closing(get_db_connection()) as conn:
        with conn, conn.cursor() as cursor:
            cursor.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(db_schema)))
        yield conn
