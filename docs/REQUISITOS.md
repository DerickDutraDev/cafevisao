# Requisitos de produto e critérios de aceite

Agrônomos, produtores e pesquisadores registram observações de campo por conta. A unidade do histórico é uma análise de uma única folha. O formulário do piloto envia Arábica. A API também reconhece o identificador conilon, com falha explícita enquanto o modelo estiver indisponível.

| ID | Requisito | Aceite |
|---|---|---|
| RF01 | Cadastro, entrada e saída com Supabase Auth | Uma sessão válida permite enviar e consultar análises. Uma conta recebe 404 ao consultar a análise de outra. |
| RF02 | Receber foto e espécie | JPEG/PNG decodificável de até 8 MiB e 16 MP, espécie arabica ou conilon. Entrada inválida retorna 413 ou 422. |
| RF03 | Registrar contexto de solo | pH opcional entre 0 e 14, preservado no histórico e no PDF. A inferência usa apenas a imagem e o modelo da espécie. |
| RF04 | Processar em segundo plano | O POST retorna 202 após gravar a imagem e a tarefa juntas. Um worker bloqueia o registro durante a inferência. Uma interrupção antes do commit permite nova tentativa. |
| RF05 | Interpretar probabilidades | Selecionar o catálogo e o modelo da espécie. Resultado acima ou igual ao limiar inclui classe, confiança e orientação do catálogo. Abaixo dele, exibir inconclusivo. |
| RF06 | Comunicar falha | Ausência do modelo, catálogo inválido ou inferência incompatível encerram a análise com falha, sem diagnóstico. |
| RF07 | Acompanhar e consultar | A interface atualiza itens pendentes. API oferece SSE e histórico paginado do proprietário. Distribuição por estado considera os registros da página exibida. |
| RF08 | Exportar relatório | PDF de uma análise concluída ou inconclusiva com foto, data no horário de Brasília, espécie, pH, pontuação, resultado e orientação. Demais estados retornam 409. |

## Contrato técnico

FastAPI autentica cada requisição no Supabase Auth. A imagem e os metadados ficam na mesma transação PostgreSQL, no esquema privado cafevisao. O worker ARQ usa Redis para agendar a leitura da fila persistente a cada três segundos. A consulta usa FOR UPDATE SKIP LOCKED. A camada de apresentação acessa somente a API de negócio e o serviço de autenticação.

O envio multipart usa POST /analyses com campos image, species e soil_ph. GET /analyses aceita limit e offset. GET /analyses/{id}, /events e /report disponibilizam resultado, fluxo de eventos e PDF. O Swagger em /docs descreve parâmetros, autenticação e exemplos de chamada.

## Aceite da IA em campo

A liberação agronômica depende da entrega dos pesos das duas espécies, da revisão dos rótulos e orientações por responsável técnico e de avaliação com imagens rotuladas de campo. Separar propriedades e plantas entre treino e avaliação, publicar tamanho amostral e matriz de confusão por espécie e confrontar a acurácia observada com a meta superior a 85%. Documentar versão, origem, licença e limitações de cada modelo. Nenhum peso treinado ou conjunto rotulado acompanhou a base inicial.

## Verificação

Testes unitários cobrem o limiar inclusivo, confiança baixa, probabilidades inválidas, tamanho e conteúdo do upload. A integração usa Supabase Auth e PostgreSQL reais, duas contas temporárias, esquema isolado e ONNX sintético. Verifica envio, leitura, posse dos registros, execução única, indisponibilidade do modelo, SSE, PDF e validação de espécie e pH. O teste chama o processamento do worker diretamente. A execução dos serviços pelo Compose cobre o agendamento real via Redis.
