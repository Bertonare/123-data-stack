.PHONY: up down build logs restart

# Start all services in the background
up:
	docker-compose up -d

# Stop all services
down:
	docker-compose down

# Rebuild all images
build:
	docker-compose build

# View logs for all services
logs:
	docker-compose logs -f

# Restart all services
restart:
	docker-compose down
	docker-compose up -d
