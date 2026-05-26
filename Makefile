.PHONY: install run dev migrate makemigration up down logs

install:
	pip install -r requirements.txt

run:
	python -m bot.main

dev: run

makemigration:
	alembic revision --autogenerate -m "$(m)"

migrate:
	alembic upgrade head

downgrade:
	alembic downgrade -1

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f bot
