# CaféVisão — Repositório Principal

> **Plataforma web de diagnóstico agrícola por visão computacional para análise de folhas de café**
> Open Source | Gratuito | Desenvolvido em time com Docker

![CaféVisão](https://img.shields.io/badge/status-em%20desenvolvimento-orange)
![Python](https://img.shields.io/badge/python-3.12+-blue)
![React](https://img.shields.io/badge/react-19-61DAFB)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Sobre o Projeto

CaféVisão é uma plataforma web que utiliza visão computacional para diagnosticar problemas em folhas de café (deficiências nutricionais, doenças, pragas), diferenciando entre Café Arábica e Conilon. O sistema gera relatórios em PDF com recomendações de tratamento.

**Público:** Agrônomos, Produtores de Café, Estudantes/Pesquisadores  
**Diferencial:** Único tool que diferencia Arábica vs Conilon  
**Meta de Acurácia:** >85% em imagens reais de campo

---

## Setup Rápido (Docker)

Todos os desenvolvedores trabalham com o mesmo ambiente via Docker.

```bash
# 1. Clonar o repositório
git clone https://github.com/DerickDutraDev/cafevisao.git
cd cafevisao

# 2. Setup inicial (verifica Docker, cria .env, build imagens)
make setup

# 3. Subir todos os serviços
make dev

# 4. Acessar:
#    Frontend: http://localhost:5173
#    Backend:  http://localhost:8000/docs
#    Supabase: http://localhost:3000
```

### Estrutura Docker

```
┌─────────────────────────────────────────────────────┐
│  Frontend (React 19 + Vite)                         │
│  http://localhost:5173                              │
└──────────────────────┬──────────────────────────────┘
                       │ REST API + SSE
┌──────────────────────┴──────────────────────────────┐
│  Backend (FastAPI)              ML Worker (ARQ)     │
│  http://localhost:8000          ONNX + OpenCV        │
└──────┬──────────────────────────────┬───────────────┘
       │                              │
┌──────┴──────┐              ┌────────┴────────┐
│  Redis      │              │  Supabase       │
│  Queue      │              │  Postgres       │
│  Cache      │              │  Auth + Storage │
│  :6379      │              │  :54321 / :3000 │
└─────────────┘              └─────────────────┘
```

### Comandos Principais

```bash
make dev              # Sobe todos os serviços
make down             # Derruba todos os serviços
make dev-logs         # Ver logs em tempo real
make build            # Rebuild todas as imagens
make migrate          # Rodar migrations do banco
make seed             # Popular dados iniciais
make publish          # Publicar imagens no Docker Hub
```

**Documentação completa:** Ver [DOCKER-SETUP.md](./docs/DOCKER-SETUP.md)

---

## Áreas de Atuação & Responsabilidades

O projeto é dividido em 4 áreas principais. Cada desenvolvedor é responsável por uma ou mais áreas.

| Área | Responsável Principal | Backup | Stack |
|------|----------------------|--------|-------|
| **Frontend** | @dev1 | @dev3 | React 19, TypeScript, Tailwind, Recharts |
| **Backend** | @dev2 | @dev4 | Python 3.12, FastAPI, ONNX Runtime |
| **DB & Infra** | @dev3 | @dev2 | Supabase, PostgreSQL, Redis, Docker |
| **Treinamento IA** | @dev4 | @dev1 | TensorFlow/PyTorch, OpenCV, ONNX |

---

## Backlog & Sprints

O backlog completo com todas as tarefas organizadas por sprint e área está no **GitHub Project Board**.

📊 **[Acessar Sprint Backlog →](https://github.com/users/DerickDutraDev/projects/2)**

### Visão Geral das Sprints

| Sprint | Nome | Período | Objetivo |
|--------|------|---------|----------|
| **M1** | Foundation | Semanas 1-2 | Auth + Upload + Docker funcionando |
| **M2** | Core ML | Semanas 3-4 | Upload → Análise → Diagnóstico |
| **M3** | Dashboard | Semanas 5-6 | Histórico + Gráficos + Recomendações |
| **M4** | Solo Data | Semanas 7-8 | Dados de solo integrados |
| **M5** | Release | Semanas 9-10 | PDF + Deploy + Documentação |

---

## Labels do Repositório

| Label | Cor | Descrição |
|-------|-----|-----------|
| `frontend` | #61DAFB | React, UI, componentes |
| `backend` | #009688 | FastAPI, endpoints, lógica |
| `database` | #336791 | Supabase, migrations, queries |
| `infra` | #FF6F00 | Docker, deploy, CI/CD |
| `ml` | #E91E63 | Treinamento, modelo, inferência |
| `bug` | #D32F2F | Correção de erro |
| `feature` | #388E3C | Nova funcionalidade |
| `priority-high` | #B71C1C | Bloqueante, crítico |
| `priority-medium` | #F57C00 | Importante, não bloqueante |
| `priority-low` | #7B1FA2 | Nice to have |

---

## Workflow Git

### Branches

```
main                    ← Produção (protegida)
├── develop             ← Integração contínua
│   ├── feature/FE-001-setup-react
│   ├── feature/BE-006-upload-endpoint
│   └── feature/IA-005-treino-efficientnet
└── release/v1.0        ← Sprint final, apenas fixes
```

### Convenção de Commits

```
<tipo>(<área>): <mensagem>

# Exemplos:
feat(frontend): adiciona componente de upload com drag-and-drop
fix(backend): corrige timeout na inferência ONNX
docs(infra): atualiza instruções de deploy
refactor(ml): otimiza pipeline de pré-processamento
chore(database): adiciona migration para tabela soil_data
```

**Tipos:** `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`  
**Áreas:** `frontend`, `backend`, `database`, `infra`, `ml`

### Pull Requests

- **Branch de origem:** `feature/ISSUE-titulo`
- **Branch de destino:** `develop`
- **Review obrigatório:** 1 aprovação de outro dev da mesma área
- **CI obrigatório:** Tests passando + lint OK
- **Squash merge** ao fazer merge em `develop`

---

## CI/CD (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [develop, main]
  pull_request:
    branches: [develop]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run backend tests
        run: docker-compose run backend pytest

  frontend-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Lint frontend
        run: docker-compose run frontend npm run lint

  ml-model-validation:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Validate ONNX model
        run: docker-compose run ml-worker python tests/validate_model.py
```

---

## Documentação

| Documento | Descrição |
|-----------|-----------|
| [README.md](./README.md) | Este arquivo |
| [DOCKER-SETUP.md](./docs/DOCKER-SETUP.md) | Setup Docker completo |
| [ARCHITECTURE.md](./docs/ARCHITECTURE.md) | Arquitetura do sistema |
| [API.md](./docs/API.md) | Documentação da API (auto-gerada pelo FastAPI) |
| [ML-MODEL.md](./docs/ML-MODEL.md) | Model card do modelo de IA |
| [CONTRIBUTING.md](./CONTRIBUTING.md) | Guia de contribuição |

---

## Contato & Suporte

| Papel | Nome | Contato |
|-------|------|---------|
| Líder do Projeto | @DerickDutraDev | derick@cafevisao.dev |
| Frontend Lead | @dev1 | - |
| Backend Lead | @dev2 | - |
| DB/Infra Lead | @dev3 | - |
| ML Lead | @dev4 | - |

**Dúvidas?** Abra uma [Discussion](https://github.com/DerickDutraDev/cafevisao/discussions) ou entre no Discord do time.

---

## Licença

Este projeto está sob a licença MIT. Ver [LICENSE](./LICENSE) para detalhes.

---

*Projeto iniciado em 28/07/2026*  
*Última atualização: 28/07/2026*
