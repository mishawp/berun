#!/bin/sh
set -eu

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv app_password BERUN_DB_PASSWORD
CREATE ROLE berun LOGIN PASSWORD :'app_password';
REVOKE CONNECT ON DATABASE berun FROM PUBLIC;
GRANT CONNECT ON DATABASE berun TO berun;
ALTER SCHEMA public OWNER TO berun;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
SQL
