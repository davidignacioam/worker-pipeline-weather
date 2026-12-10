from contextlib import closing

from config.database import CREATE_TABLE_SQL, get_db_connection


def create_weather_data_table():
    """Create the table without overwriting existing observations."""
    with closing(get_db_connection()) as conn, conn, conn.cursor() as cursor:
        cursor.execute(CREATE_TABLE_SQL)


if __name__ == "__main__":
    create_weather_data_table()
