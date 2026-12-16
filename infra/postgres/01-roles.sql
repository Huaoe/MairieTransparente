\set ON_ERROR_STOP on
\getenv pipeline_password PIPELINE_DB_PASSWORD
\getenv web_password WEB_DB_PASSWORD

SELECT format('CREATE ROLE mairie_pipeline LOGIN PASSWORD %L', :'pipeline_password') \gexec
SELECT format('CREATE ROLE mairie_web LOGIN PASSWORD %L', :'web_password') \gexec
