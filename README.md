# CaféVisão

Ferramenta de portfólio para explorar a distribuição de cores em fotografias de folhas de café. O tema surgiu em uma proposta acadêmica de grupo. Esta versão dá continuidade individual ao projeto com um fluxo de análise executado no navegador.

## Experimentar

Baixe o ZIP em **Code → Download ZIP**, extraia e abra **docs/index.html** no Chrome ou Edge. Não é necessário instalar dependências. Clique em **Experimentar com ilustração** para explorar os controles ou escolha uma fotografia JPEG, PNG ou WebP de até 12 MB.

1. Centralize a folha na fotografia. Informe Arábica ou Conilon se souber a espécie.
2. Ajuste o retângulo central para reduzir a presença do fundo.
3. Consulte a porcentagem de verde, amarelo, marrom e outras cores. Use **Imprimir ou salvar PDF** para guardar a foto, a região selecionada e os resultados.

## Como funciona

A aplicação usa JavaScript e Canvas 2D. Redimensiona a foto para até 900 pixels no maior lado, descarta pixels com alfa abaixo de 128 e classifica o restante por faixas de matiz, saturação e brilho. Cada porcentagem usa como denominador os pixels considerados na região. A imagem permanece no dispositivo.

## Limitações e origem

A classificação descreve cores e depende da luz e do recorte. A espécie é informada pela pessoa que envia a foto. Identificar doenças e recomendar tratamentos exigiria dados rotulados e validação agronômica.

O protótipo acadêmico original incluía estruturas para React, FastAPI, Redis, Supabase e um worker de inferência. O diretório models não trazia pesos treinados e o worker retornava um resultado fixo. Esses componentes históricos não participam do fluxo demonstrável em docs/index.html.
