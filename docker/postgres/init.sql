\getenv app_password BERUN_DB_PASSWORD
SELECT EXISTS (SELECT FROM pg_roles WHERE rolname = 'berun') AS role_exists \gset
\if :role_exists
    ALTER ROLE berun LOGIN PASSWORD :'app_password';
\else
    CREATE ROLE berun LOGIN PASSWORD :'app_password';
\endif

REVOKE CONNECT ON DATABASE berun FROM PUBLIC;
GRANT CONNECT ON DATABASE berun TO berun;
ALTER SCHEMA public OWNER TO berun;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
