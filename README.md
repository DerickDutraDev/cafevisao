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
git clone https://github.com/seu-time/cafevisao.git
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

## Sprints & Backlog por Área

### Sprint 1 — Foundation (Semanas 1-2)

**Objetivo:** Estrutura base funcionando com auth e upload de imagem.

#### Frontend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| FE-001 | Setup React + Vite + Tailwind no Docker | 🔴 Alta | ○ Backlog |
| FE-002 | Página de Login/Cadastro | 🔴 Alta | ○ Backlog |
| FE-003 | Context de autenticação (Zustand) | 🔴 Alta | ○ Backlog |
| FE-004 | Protected routes middleware | 🔴 Alta | ○ Backlog |
| FE-005 | Landing page responsiva | 🟡 Média | ○ Backlog |

#### Backend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| BE-001 | Setup FastAPI + estrutura src layout | 🔴 Alta | ○ Backlog |
| BE-002 | Integração com Supabase Auth | 🔴 Alta | ○ Backlog |
| BE-003 | Endpoint health check | 🔴 Alta | ○ Backlog |
| BE-004 | Setup Redis + ARQ queue | 🟡 Média | ○ Backlog |
| BE-005 | Configuração de variáveis de ambiente | 🔴 Alta | ○ Backlog |

#### DB & Infra
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| DB-001 | Schema inicial (users, analyses) | 🔴 Alta | ○ Backlog |
| DB-002 | Configurar Supabase Auth (email/senha) | 🔴 Alta | ○ Backlog |
| DB-003 | Storage bucket para imagens | 🔴 Alta | ○ Backlog |
| DB-004 | RLS policies básicas | 🔴 Alta | ○ Backlog |
| DB-005 | Migrations + seed scripts | 🟡 Média | ○ Backlog |
| INFRA-001 | Docker Compose completo | 🔴 Alta | ○ Backlog |
| INFRA-002 | Script de setup automatizado | 🔴 Alta | ○ Backlog |

#### Treinamento IA
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| IA-001 | Curadoria de dataset (PlantVillage + reais) | 🔴 Alta | ○ Backlog |
| IA-002 | Definição das classes de classificação | 🔴 Alta | ○ Backlog |
| IA-003 | Setup ambiente de treino (GPU se possível) | 🟡 Média | ○ Backlog |
| IA-004 | Primeiro baseline com MobileNetV2 | 🟡 Média | ○ Backlog |

---

### Sprint 2 — Core ML Pipeline (Semanas 3-4)

**Objetivo:** Upload de imagem → análise ML → resultado com diagnóstico.

#### Frontend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| FE-006 | Componente de upload com drag-and-drop | 🔴 Alta | ○ Backlog |
| FE-007 | Preview de imagem antes do envio | 🔴 Alta | ○ Backlog |
| FE-008 | Tela de "analisando..." com SSE status | 🔴 Alta | ○ Backlog |
| FE-009 | Exibição do resultado com bounding boxes | 🔴 Alta | ○ Backlog |
| FE-010 | Score de confiança visual (progress bar) | 🟡 Média | ○ Backlog |

#### Backend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| BE-006 | Endpoint de upload para Supabase Storage | 🔴 Alta | ○ Backlog |
| BE-007 | Integração com ARQ worker | 🔴 Alta | ○ Backlog |
| BE-008 | Pipeline OpenCV (resize, normalize, color) | 🔴 Alta | ○ Backlog |
| BE-009 | Inferência ONNX Runtime | 🔴 Alta | ○ Backlog |
| BE-010 | SSE endpoint para status em tempo real | 🔴 Alta | ○ Backlog |
| BE-011 | Postprocessing (bounding boxes, confidence) | 🔴 Alta | ○ Backlog |

#### DB & Infra
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| DB-006 | Tabela analyses com metadata completa | 🔴 Alta | ○ Backlog |
| DB-007 | Storage policies (acesso por usuário) | 🔴 Alta | ○ Backlog |
| INFRA-003 | ML Worker Dockerfile (ONNX + OpenCV) | 🔴 Alta | ○ Backlog |
| INFRA-004 | Volume para modelos (/models) | 🟡 Média | ○ Backlog |

#### Treinamento IA
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| IA-005 | Treino EfficientNetV2-S com dataset real | 🔴 Alta | ○ Backlog |
| IA-006 | Avaliação: acurácia >85% em test split | 🔴 Alta | ○ Backlog |
| IA-007 | Export para ONNX com quantização | 🔴 Alta | ○ Backlog |
| IA-008 | Benchmark de inferência (<30s em CPU) | 🔴 Alta | ○ Backlog |
| IA-009 | Documentar model card | 🟡 Média | ○ Backlog |

---

### Sprint 3 — Dashboard & User Experience (Semanas 5-6)

**Objetivo:** Histórico de análises, dashboard com gráficos, recomendações.

#### Frontend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| FE-011 | Página de histórico com filtros | 🔴 Alta | ○ Backlog |
| FE-012 | Página de detalhe da análise | 🔴 Alta | ○ Backlog |
| FE-013 | Dashboard summary (métricas chave) | 🔴 Alta | ○ Backlog |
| FE-014 | Gráfico radar (Recharts) — nutrientes | 🟡 Média | ○ Backlog |
| FE-015 | Timeline de saúde — evolução | 🟡 Média | ○ Backlog |
| FE-016 | Exibição de recomendações de tratamento | 🔴 Alta | ○ Backlog |
| FE-017 | Seleção de espécie (Arábica/Conilon) | 🔴 Alta | ○ Backlog |

#### Backend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| BE-012 | Endpoint: listar análises com filtros | 🔴 Alta | ○ Backlog |
| BE-013 | Endpoint: detalhe da análise | 🔴 Alta | ○ Backlog |
| BE-014 | Endpoint: dashboard metrics | 🔴 Alta | ○ Backlog |
| BE-015 | Banco de dados de recomendações | 🔴 Alta | ○ Backlog |
| BE-016 | Diferenciação Arábica vs Conilon | 🔴 Alta | ○ Backlog |
| BE-017 | Engine de recomendações por espécie | 🔴 Alta | ○ Backlog |

#### DB & Infra
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| DB-008 | Tabela recommendations | 🔴 Alta | ○ Backlog |
| DB-009 | Seed de recomendações (agronomo review) | 🔴 Alta | ○ Backlog |
| DB-010 | Queries otimizadas para dashboard | 🟡 Média | ○ Backlog |

#### Treinamento IA
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| IA-010 | Conditional model: Arábica vs Conilon | 🟡 Média | ○ Backlog |
| IA-011 | Validação cruzada por espécie | 🟡 Média | ○ Backlog |

---

### Sprint 4 — Dados de Solo & Visualizações (Semanas 7-8)

**Objetivo:** Input manual de dados de solo, cruzamento com diagnóstico foliar.

#### Frontend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| FE-018 | Formulário de dados de solo | 🟡 Média | ○ Backlog |
| FE-019 | Conceito de propriedade/talhão | 🟡 Média | ○ Backlog |
| FE-020 | Visualização cruzada solo + folha | 🟡 Média | ○ Backlog |
| FE-021 | Design responsivo mobile (campo) | 🟡 Média | ○ Backlog |

#### Backend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| BE-018 | CRUD de soil_data | 🟡 Média | ○ Backlog |
| BE-019 | CRUD de propriedades/talhões | 🟡 Média | ○ Backlog |
| BE-020 | Endpoint: cruzar solo + análise foliar | 🟡 Média | ○ Backlog |

#### DB & Infra
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| DB-011 | Tabela soil_data | 🟡 Média | ○ Backlog |
| DB-012 | Tabela properties + talhões | 🟡 Média | ○ Backlog |
| DB-013 | Relacionamentos solo ↔ análise | 🟡 Média | ○ Backlog |

#### Treinamento IA
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| IA-012 | Análise de correlação solo-folha | 🟢 Baixa | ○ Backlog |

---

### Sprint 5 — Relatórios & Deploy (Semanas 9-10)

**Objetivo:** PDF reports, CSV export, deploy em produção.

#### Frontend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| FE-022 | Botão "Gerar PDF" na análise | 🔴 Alta | ○ Backlog |
| FE-023 | Botão "Exportar CSV" no histórico | 🔴 Alta | ○ Backlog |
| FE-024 | Preview do relatório antes download | 🟡 Média | ○ Backlog |
| FE-025 | Polimento visual final | 🟡 Média | ○ Backlog |

#### Backend
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| BE-021 | WeasyPrint: geração de PDF | 🔴 Alta | ○ Backlog |
| BE-022 | Template Jinja2 do relatório | 🔴 Alta | ○ Backlog |
| BE-023 | Disclaimer legal no PDF | 🔴 Alta | ○ Backlog |
| BE-024 | Endpoint: export CSV | 🔴 Alta | ○ Backlog |
| BE-025 | Health check para Supabase pause | 🟡 Média | ○ Backlog |

#### DB & Infra
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| DB-014 | Otimização queries para relatórios | 🟡 Média | ○ Backlog |
| INFRA-005 | Deploy Render (MVP) | 🔴 Alta | ○ Backlog |
| INFRA-006 | Deploy Cloud Run (produção) | 🔴 Alta | ○ Backlog |
| INFRA-007 | Health check cron (Supabase) | 🔴 Alta | ○ Backlog |
| INFRA-008 | Monitoring + error tracking | 🟡 Média | ○ Backlog |
| INFRA-009 | CI/CD pipeline (GitHub Actions) | 🟡 Média | ○ Backlog |

#### Treinamento IA
| Issue | Título | Prioridade | Status |
|-------|--------|------------|--------|
| IA-013 | Revisão final do modelo (agronomo) | 🔴 Alta | ○ Backlog |
| IA-014 | Documentação de limitações | 🟡 Média | ○ Backlog |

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
| `docs` | #1976D2 | Documentação |
| `priority-high` | #B71C1C | Bloqueante, crítico |
| `priority-medium` | #F57C00 | Importante, não bloqueante |
| `priority-low` | #7B1FA2 | Nice to have |

---

## Milestones

| Milestone | Data | Descrição |
|-----------|------|-----------|
| **M1: Foundation** | Semana 2 | Auth + Upload + Docker funcionando |
| **M2: Core ML** | Semana 4 | Upload → Análise → Diagnóstico |
| **M3: Dashboard** | Semana 6 | Histórico + Gráficos + Recomendações |
| **M4: Solo Data** | Semana 8 | Dados de solo integrados |
| **M5: Release** | Semana 10 | PDF + Deploy + Documentação |

---

## Workflow Git

### Branches

```
main                    ← Produção (protegida)
├── develop             ← Integração contínua
│   ├── feature/FE-001-setup-react
│   ├── feature/BE-006-upload-endpoint
│   ├── feature/DB-001-schema-inicial
│   └── feature/IA-005-treino-efficientnet
├── release/v1.0        ← Sprint final, apenas fixes
└── hotfix/*            ← Correções urgentes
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

## Roadmap Visual

```
Sprint 1 ──────► Sprint 2 ──────► Sprint 3 ──────► Sprint 4 ──────► Sprint 5
Foundation       Core ML          Dashboard        Solo Data        Relatórios
(Auth+Upload)    (Upload→Diag)    (Hist+Charts)    (Integração)     (PDF+Deploy)
   ↓                 ↓                 ↓                ↓                ↓
Semanas 1-2      Semanas 3-4      Semanas 5-6      Semanas 7-8      Semanas 9-10
```

---

## Contato & Suporte

| Papel | Nome | Contato |
|-------|------|---------|
| Líder do Projeto | @derick | derick@cafevisao.dev |
| Frontend Lead | @dev1 | - |
| Backend Lead | @dev2 | - |
| DB/Infra Lead | @dev3 | - |
| ML Lead | @dev4 | - |

**Dúvidas?** Abra uma [Discussion](https://github.com/seu-time/cafevisao/discussions) ou entre no Discord do time.

---

## Licença

Este projeto está sob a licença MIT. Ver [LICENSE](./LICENSE) para detalhes.

---

*Projeto iniciado em 28/07/2026*
*Última atualização: 28/07/2026*
