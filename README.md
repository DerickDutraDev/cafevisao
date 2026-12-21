# CaféVisão

[![CI/CD do CaféVisão](https://github.com/DerickDutraDev/cafevisao/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DerickDutraDev/cafevisao/actions/workflows/ci.yml)

O CaféVisão é um piloto de **triagem de folhas de café Arábica por fotografia**. A pessoa envia uma foto aproximada da região da folha, acompanha a análise no histórico privado e pode baixar um relatório PDF com o resultado, a confiança do modelo e uma orientação.

| O que avaliar | Comportamento do piloto |
|---|---|
| Cobertura | Cinco classes: cercosporiose, aspecto saudável, ferrugem, bicho-mineiro e mancha de Phoma. |
| Incerteza | Abaixo de 75% de confiança, o resultado aparece como inconclusivo. Essa porcentagem é um limiar de decisão. A acurácia em lavouras brasileiras ainda precisa ser medida. |
| Privacidade | Cada conta consulta apenas suas análises e relatórios. A inferência roda localmente com os pesos ONNX incluídos no repositório. |
| Escopo | Conilon e deficiências nutricionais ficam para etapas futuras. O pH opcional acompanha o relatório como dado de campo. |

## Prévia no celular

<img src="docs/login.png" width="30%" alt="Login do CaféVisão"> <img src="docs/amostra.png" width="30%" alt="Captura da folha e registro de pH"> <img src="docs/painel.png" width="30%" alt="Painel de acompanhamento de uma conta de teste">

## Experimentar o fluxo completo

**Pré-requisitos:** Git, Python 3.12+, Docker com Compose v2 e Supabase CLI (versão testada: 2.113.0). Com o Docker iniciado, execute:

```sh
git clone https://github.com/DerickDutraDev/cafevisao.git
cd cafevisao
python scripts/local.py setup
docker compose up -d --build
```

1. Abra a [aplicação local](http://localhost:5173), crie uma conta e entre.
2. Envie uma foto aproximada de uma folha de Arábica em JPEG ou PNG, com até 8 MiB e 16 megapixels.
3. Confira a prévia e clique em **Analisar folha**. Acompanhe o histórico e clique em **Baixar PDF** para conferir a foto, a pontuação, a orientação e os dados da amostra.

Em novas análises inconclusivas, o histórico e o PDF mostram a hipótese mais provável e explicam por que a pontuação ficou abaixo do limiar. Registros antigos preservam a orientação original.

Para encerrar preservando os dados, execute `docker compose down` e `supabase stop`. O projeto também inclui uma [demonstração estática](docs/index.html) de análise visual no navegador. O roteiro acima exercita a aplicação com autenticação, banco e IA.

## Como funciona

O frontend React envia a imagem à API FastAPI. A API verifica a sessão no Supabase Auth e grava a amostra no PostgreSQL. Um worker agendado por ARQ e Redis executa o EfficientNet-B0 com ONNX Runtime e salva o resultado. O histórico e o PDF consultam esse registro. [API interativa local](http://localhost:8000/docs) · [Origem, licença e limitações do modelo](docs/ML-MODEL.md)

## Testes e entrega contínua

O GitHub Actions executa os testes unitários e de integração com Supabase e o modelo ONNX, além de lint e build do frontend. A integração cobre o envio autenticado, o isolamento entre contas, o PDF e a comparação do resultado com o modelo original. Após a aprovação dessas verificações em um push para `main`, a execução disponibiliza um ZIP do projeto com os pesos, identificado pelo SHA do commit. Baixe-o em **Actions → execução → Artifacts**. A publicação desse pacote é a etapa de entrega contínua.

Para repetir as verificações localmente, inicie o Supabase pelo setup acima, ative um ambiente virtual Python e use Node.js 22 com npm:

```sh
python -m pip install -r backend/requirements-test.txt
python scripts/local.py test
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend run build
```

[Requisitos e critérios de aceite](docs/REQUISITOS.md) · [Guia do ambiente](docs/DOCKER-SETUP.md) · [Execuções no GitHub Actions](https://github.com/DerickDutraDev/cafevisao/actions/workflows/ci.yml)

O painel resume as dez análises mais recentes da conta. A busca do histórico filtra a página aberta. Interface adaptada do [DashGo de GabriellArthur](https://github.com/GabriellArthur/DashGo-ReactJs), sob [licença MIT](frontend/public/DashGo-LICENSE.txt).

Login inspirado no [Login Page 01 da Colorlib](https://github.com/ColorlibHQ/login-form-templates/tree/main/login-page-01). Fotografia de [Forest e Kim Starr](https://commons.wikimedia.org/wiki/File:Starr_070308-5472_Coffea_arabica.jpg), redimensionada e convertida para WebP, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
