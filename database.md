# Database configuration

Docker Compose creates an isolated PostgreSQL database automatically. It does not
publish a host port. For a separate local database, set these variables in the
shell before running the Python CLI:

- `POSTGRESQL_SERVER` (default: `127.0.0.1`)
- `POSTGRESQL_PORT` (default: `5432`)
- `POSTGRESQL_DATABASE` (default: `weather`)
- `POSTGRESQL_USER` (default: `weather`)
- `POSTGRESQL_PASSWORD` (no default outside Compose)

Do not commit real passwords. The Compose password is only for the demo database.
