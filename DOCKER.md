# Run Hotel PMS with Docker

This is an optional, local-only setup. It uses the original MySQL schema in a fresh container and does not access your existing MySQL database, credentials or Python virtual environment.

## Requirements

Install and start [Docker Desktop](https://docs.docker.com/get-docker/desktop/) (or Docker Engine with the Compose plugin on Linux). On Apple Silicon, choose the Apple Silicon installer.

## Start

From the repository root (which contains Dockerfile, compose.yaml, app.py and hotel-reservation-system.sql):

```bash
docker compose up --build
```

First launch downloads the official Python and MySQL images, installs Python packages, initializes an isolated database from the original SQL, and starts Flask after MySQL is ready. The first launch may take a few minutes.

Visit http://127.0.0.1:8080.

Only the local browser can access the web port. No port is published for MySQL. The demo-only database password is deliberately public and must not be reused anywhere else. The MySQL root password is random. Do not publish the database initialization log or expose this stack to the internet.

## Test

In a separate terminal:

```bash
docker compose ps
docker compose exec web python database.py
```

Verify that there are 10 rooms and create a fictional guest and reservation, view the calendar, record a fictional payment, and inspect reports.

## Stop or restart

Press Ctrl+C in the terminal running Compose, or run:

```bash
docker compose down
```

The named volume keeps the demo database records. Run `docker compose up --build` to start again.

The original sample SQL and date-adjustment script run only on the first initialization of a fresh Docker volume. A fresh volume is required to restart the sample dates relative to today. Do not remove a volume unless you intentionally want to permanently delete that Docker-only demo database.

## Scope

This is a local portfolio configuration, not an internet-facing deployment. Flask's development server is bound inside the container and mapped only to 127.0.0.1 on the host. Authentication, HTTPS and production hosting are separate work.

The Docker configuration was checked structurally, but the build environment did not have a Docker engine. Verify the end-to-end startup on your machine before marking the Docker workflow tested.
