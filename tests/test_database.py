import pytest

from config.database import CREATE_TABLE_SQL


@pytest.mark.integration
def test_schema_creation_is_repeatable(db_connection):
    with db_connection, db_connection.cursor() as cursor:
        cursor.execute(CREATE_TABLE_SQL)
        cursor.execute(CREATE_TABLE_SQL)
        cursor.execute("SELECT COUNT(*) FROM weather_data")
        assert cursor.fetchone() == (0,)
