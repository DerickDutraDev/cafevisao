#!/bin/bash
set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  CaféVisão — Setup Inicial"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "✗ Docker não encontrado. Instale: https://docs.docker.com/get-docker/"
    exit 1
fi
echo "✓ Docker $(docker --version | awk '{print $3}')"

# 2. Verificar Docker Compose
if ! docker compose version &> /dev/null; then
    echo "✗ Docker Compose não encontrado."
    exit 1
fi
echo "✓ Docker Compose $(docker compose version --short)"

# 3. Copiar .env se não existir
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ .env criado a partir de .env.example"
    echo "  ⚠ Edite .env com suas chaves do Supabase"
else
    echo "✓ .env já existe"
fi

# 4. Gerar chaves Supabase (se não configuradas)
if grep -q "your-anon-key" .env; then
    echo ""
    echo "─── Gerando chaves Supabase ───"
    echo "Execute: docker-compose run supabase supabase init"
    echo "Depois:  docker-compose run supabase supabase start"
    echo "Copie as chaves geradas para .env"
fi

# 5. Criar diretórios
mkdir -p models
mkdir -p supabase/migrations
echo "✓ Diretórios criados"

# 6. Build das imagens
echo ""
echo "─── Build das imagens (pode demorar 5-10 min) ───"
docker-compose build

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Setup completo!"
echo ""
echo "  Próximo: docker-compose up -d"
echo "  Frontend: http://localhost:5173"
echo "  Backend:  http://localhost:8000/docs"
echo "  Supabase: http://localhost:3000"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
