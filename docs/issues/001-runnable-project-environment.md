# Runnable Project Environment

Status: done

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Set up a reproducible Docker-based project environment so the team can run notebooks, tests, and project code in the same way.

## Work

- Add or update the Docker and Docker Compose setup for the project.
- Run Jupyter inside the Docker environment.
- Add the Python dependencies needed for data loading, notebooks, testing, Parquet output, Kafka, Spark, API access, and web scraping.
- Make sure reusable code can be imported from notebooks inside the container.
- Mount the project and configured data directories into the container.
- Add a small setup or smoke notebook that proves the environment is usable.
- Document the basic Docker startup commands in the repository.
- Keep real cluster credentials and group numbers outside Git.

## Done when

- [x] The project can be started from a clean checkout with Docker Compose.
- [x] Jupyter opens from the Docker environment and can run a smoke notebook.
- [x] The smoke notebook imports reusable project code from inside the container.
- [x] The smoke notebook can read the configured mounted data directories.
- [x] The test command runs successfully inside the container.
- [x] Setup instructions document the Docker startup and test commands without requiring secrets or local-only paths.
- [x] Environment variables for Spark, Kafka, and JupyterHub are documented but not filled with real credentials.

## Depends on

None - can start immediately.

## Comments

- Implemented Docker Compose, a Jupyter/PySpark-based Docker image, Python project packaging, environment smoke helpers, a German smoke notebook, `.env.example`, setup documentation, and fixture-based smoke tests.
- Verification passed with `python3 -m pytest`, `docker compose build`, `docker compose run --rm jupyter pytest`, notebook execution through `jupyter nbconvert --execute`, and an internal Jupyter HTTP smoke returning status `200`.
- Follow-up fix: local Docker Jupyter now starts without a token and publishes only on `127.0.0.1` to avoid stale browser-cookie/JupyterLab-workspace `403 Forbidden` errors while keeping the service local to the machine.
