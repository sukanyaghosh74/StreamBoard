up:
	docker compose up --build

down:
	docker compose down

migrate:
	docker compose run --rm backend alembic upgrade head

seed:
	docker compose run --rm backend python app/services/seed_data.py

test:
	docker compose run --rm backend pytest
	docker compose run --rm frontend npm run test

lint:
	docker compose run --rm backend ruff app
	docker compose run --rm backend black --check app
	docker compose run --rm backend isort --check-only app
	docker compose run --rm frontend npm run lint
	docker compose run --rm frontend npm run format:check

build:
	docker compose build

worker:
	docker compose run --rm worker celery -A celery_worker.celery worker --loglevel=info

.PHONY: up down migrate seed test lint build worker
