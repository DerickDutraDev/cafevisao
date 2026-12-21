.PHONY: setup dev dev-logs logs build migrate down test publish
setup:
	python scripts/local.py setup
dev: setup
	docker compose up -d --build
dev-logs logs:
	docker compose logs -f
build:
	docker compose build
migrate:
	supabase migration up --local
test:
	python scripts/local.py test
down:
	docker compose down
	supabase stop
publish:
	bash scripts/publish.sh
