# Desenvolvimento local

Instale Docker com Compose v2, Python 3.12+ e a CLI do Supabase (versão verificada 2.113.0). Execute na raiz, em PowerShell ou Bash.

```sh
python scripts/local.py setup
docker compose up -d --build
```

O setup inicia o Supabase local, aplica migrações pendentes e configura a chave pública em .env. O Compose inicia React, FastAPI, Redis e o worker. A aplicação usa http://localhost:5173, a documentação interativa usa http://localhost:8000/docs e o Studio usa http://localhost:3000. As portas locais do Supabase são 54321 (gateway) e 54322 (PostgreSQL). No Linux o gateway do Supabase e a porta do PostgreSQL devem aceitar conexões vindas da rede Docker.

Cadastre uma conta na tela inicial, selecione a espécie e envie uma imagem. O piloto inclui os pesos experimentais para Arábica. Consulte [a documentação do modelo](ML-MODEL.md) para reproduzir a exportação.

## Testes

Crie e ative um ambiente virtual e execute na raiz com o Supabase local iniciado:

```sh
python -m pip install -r backend/requirements-test.txt
python scripts/local.py test
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend run build
```

O comando de teste obtém as credenciais da instância local, cria contas e um esquema temporários e os remove ao terminar. O frontend utiliza variáveis VITE_SUPABASE_URL, VITE_SUPABASE_ANON_KEY e VITE_API_URL definidas no Compose. Para hospedar o bundle estático, forneça essas variáveis durante o build Vite.

Para ver os logs, execute `docker compose logs -f`. Para encerrar preservando os dados, execute `docker compose down` e `supabase stop`. Novas migrações podem ser aplicadas com `supabase migration up --local`.
