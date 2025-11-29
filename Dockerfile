FROM postgres:15

ENV POSTGRES_DB=radardb
ENV POSTGRES_USER=postgres
ENV POSTGRES_PASSWORD=ayoub

# copie le script SQL d'initialisation
COPY radar_readings.sql /docker-entrypoint-initdb.d/

EXPOSE 5432