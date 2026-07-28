.PHONY: dev build down clean setup publish logs

# ─── Desenvolvimento ─────────────────────────────────────
dev:                # Sobe todos os serviços em dev mode
	docker-compose up --build -d
	@echo "✓ Frontend: http://localhost:5173"
	@echo "✓ Backend:  http://localhost:8000"
	@echo "✓ API Docs: http://localhost:8000/docs"
	@echo "✓ Supabase: http://localhost:3000"

dev-logs:         # Ver logs em tempo real
	docker-compose logs -f

dev-backend:      # Sobe só backend + deps
	docker-compose up --build backend redis supabase -d

dev-frontend:     # Sobe só frontend
	docker-compose up --build frontend -d

# ─── Build & Publish ────────────────────────────────────
build:            # Build todas as imagens
	docker-compose build --no-cache

build-backend:    # Build só backend
	docker build -t cafevisao/backend:latest ./backend

build-frontend:   # Build só frontend
	docker build -t cafevisao/frontend:latest ./frontend

build-worker:     # Build só ML worker
	docker build -t cafevisao/ml-worker:latest ./ml-worker

publish:          # Publicar no Docker Hub
	./scripts/publish.sh

# ─── Database ────────────────────────────────────────────
migrate:          # Rodar migrations
	docker-compose exec backend python -m alembic upgrade head

seed:             # Popular dados iniciais
	docker-compose exec backend python scripts/seed.py

reset-db:         # Resetar banco (CUIDADO!)
	docker-compose exec supabase psql -U postgres -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
	$(MAKE) migrate
	$(MAKE) seed

# ─── Manutenção ──────────────────────────────────────────
down:             # Derruba todos os serviços
	docker-compose down

clean:            # Limpa tudo (volumes incluídos)
	docker-compose down -v --rmi local

logs:             # Ver logs
	docker-compose logs -f $(service)

shell-backend:    # Shell no container backend
	docker-compose exec backend bash

shell-db:         # Shell no Postgres
	docker-compose exec supabase psql -U postgres

# ─── Setup Inicial ──────────────────────────────────────
setup:            # Primeiro setup do projeto
	chmod +x scripts/setup.sh scripts/publish.sh
	./scripts/setup.sh
