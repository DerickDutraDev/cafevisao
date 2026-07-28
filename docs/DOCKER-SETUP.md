# Docker Development Environment — CaféVisão

**Criado:** 2026-07-28  
**Objetivo:** Ambiente de desenvolvimento idêntico para todo o time via containers Docker

---

## Por que Docker?

| Benefício | Impacto |
|-----------|---------|
| **Ambiente idêntico** | Todo o time roda as mesmas versões de Python, Node, Redis, Postgres |
| **Onboarding rápido** | Novo dev roda `make setup` e está pronto em minutos |
| **Isolamento** | Dependências não conflitam com o sistema host |
| **Reprodutibilidade** | Bugs reproduzidos localmente = bugs em produção |
| **CI/CD ready** | Mesmo Dockerfile serve para deploy |

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                    docker-compose.yml                             │
│                                                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │  frontend    │  │  backend    │  │  ml-worker              │  │
│  │  React:5173  │  │  FastAPI:8000│  │  ARQ Worker (ONNX+CV)   │  │
│  │  Vite dev    │  │  Hot reload │  │  ONNX Runtime            │  │
│  │  Tailwind    │  │  SSE stream │  │  OpenCV                  │  │
│  └──────┬───────┘  └──────┬──────┘  └──────────┬──────────────┘  │
│         │                  │                     │                  │
│  ┌──────┴──────────────────┴─────────────────────┴──────────────┐ │
│  │                        Network: cafevisao-net                  │ │
│  └──────┬──────────────────┬─────────────────────┬──────────────┘ │
│         │                  │                     │                  │
│  ┌──────┴───────┐  ┌──────┴──────┐  ┌──────────┴──────────────┐  │
│  │  redis        │  │  supabase   │  │  supabase-studio        │  │
│  │  :6379        │  │  (kong)     │  │  :3000 (admin UI)       │  │
│  │  ARQ queue    │  │  :54321     │  │                          │  │
│  │  Cache        │  │  Postgres   │  │  Visual DB management   │  │
│  └───────────────┘  │  Auth       │  └─────────────────────────┘  │
│                      │  Storage    │                                │
│                      │  Realtime   │                                │
│                      └─────────────┘                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## Serviços

| Serviço | Image | Porta | Descrição |
|---------|-------|-------|-----------|
| **frontend** | `node:22-alpine` | 5173 | React + Vite com hot reload |
| **backend** | `python:3.12-slim` | 8000 | FastAPI com uvicorn --reload |
| **ml-worker** | `python:3.12-slim` | - | ARQ worker + ONNX Runtime + OpenCV (1GB RAM limit) |
| **redis** | `redis:7-alpine` | 6379 | Queue backend + cache |
| **supabase** | `supabase/supabase-dev` | 54321, 3000, 54322 | Postgres + Auth + Storage + Studio |

---

## Arquivos Docker

```
cafevisao/
├── docker-compose.yml          # Orquestração principal
├── .env.example                # Template de variáveis
├── Makefile                    # Comandos rápidos
├── backend/
│   ├── Dockerfile              # FastAPI
│   └── .dockerignore
├── frontend/
│   ├── Dockerfile              # React + Vite
│   └── .dockerignore
├── ml-worker/
│   ├── Dockerfile              # ONNX + OpenCV
│   └── .dockerignore
├── supabase/
│   ├── config.toml             # Configuração Supabase local
│   └── migrations/
└── scripts/
    ├── setup.sh                # Primeiro setup
    └── publish.sh              # Publicar imagens
```

---

## Comandos Principais

```bash
# Setup inicial
make setup              # Verifica Docker, cria .env, build imagens

# Desenvolvimento
make dev                # Sobe todos os serviços
make down               # Derruba todos
make dev-logs           # Logs em tempo real
make logs backend       # Logs de um serviço específico

# Database
make migrate            # Rodar migrations
make seed               # Popular dados iniciais
make reset-db           # Reset completo (CUIDADO!)

# Debug
make shell-backend      # Shell no container backend
make shell-db           # Shell no Postgres

# Build & Deploy
make build              # Rebuild todas as imagens
make publish            # Publicar no Docker Hub
```

---

## Quick Start (para o time)

```bash
# 1. Clonar
git clone https://github.com/DerickDutraDev/cafevisao.git
cd cafevisao

# 2. Setup
make setup

# 3. Rodar
make dev

# 4. Acessar
# Frontend: http://localhost:5173
# Backend:  http://localhost:8000/docs
# Supabase: http://localhost:3000
```

---

## Estratégias de Publicação

### Opção A: Docker Hub (Recomendado)
- **Custo:** Gratuito (unlimited public repos)
- **Pull limit:** 100 pulls/6h (anonymous), 200 (authenticated free)
- **Ideal para:** Times de 2-5 devs

### Opção B: GitHub Container Registry (GHCR)
- **Custo:** Gratuito com GitHub (2GB storage, 1GB transfer/mês free)
- **Integração:** Direta com repositório GitHub
- **Ideal para:** Times que já usam GitHub

---

*Documento criado: 2026-07-28*  
*Atualizado: 2026-07-28*
