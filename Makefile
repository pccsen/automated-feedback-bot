.PHONY: help setup up down logs migrate migrate-create test clean

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Initial setup: copy .env.example to .env
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "Created .env file. Please edit it and add your TELEGRAM_BOT_TOKEN."; \
	else \
		echo ".env file already exists."; \
	fi

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Show logs from all services
	docker-compose logs -f

migrate: ## Run database migrations
	docker-compose exec api alembic upgrade head

migrate-create: ## Create a new migration (usage: make migrate-create MESSAGE="description")
	docker-compose exec api alembic revision --autogenerate -m "$(MESSAGE)"

init-db: ## Initialize database with migrations
	docker-compose up -d db redis
	sleep 5
	docker-compose exec -T api alembic upgrade head

restart: ## Restart all services
	docker-compose restart

clean: ## Remove all containers and volumes
	docker-compose down -v

