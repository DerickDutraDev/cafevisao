# Piloto de triagem de Arábica

O piloto inclui uma conversão ONNX do EfficientNet-B0 de Huyt para classificação de regiões de folhas de café Arábica. Os cinco índices representam, nesta ordem, cercosporiose, aspecto saudável, ferrugem, bicho-mineiro e mancha de Phoma. As orientações em português foram redigidas para o piloto. A validação agronômica em lavouras brasileiras permanece pendente. O conjunto de teste do autor incluiu somente nove exemplos saudáveis. [Ficha original de Huyt](https://huggingface.co/Huyt/arabica-coffee-leaf-disease-efficientnet-b0/tree/252d26841543befab22880876f8ca91543230aab)

## Origem e modificações

Pesos de Huyt, revisão 252d26841543befab22880876f8ca91543230aab, publicados sob [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). O CaféVisão converteu os pesos Safetensors para ONNX, incorporou a normalização e o softmax ao grafo e traduziu os rótulos. O autor indica uso em pesquisa e educação. O arquivo labels.json preserva também os nomes originais.

## Inferência

O worker orienta a imagem pelo EXIF, converte para RGB, redimensiona o lado menor para 256 pixels com interpolação bicúbica e recorta os 224 × 224 pixels centrais. O tensor NCHW float32 contém intensidades entre zero e um. A primeira saída contém cinco probabilidades. Abaixo do limiar configurado em MODEL_CONFIDENCE_THRESHOLD (padrão 0.75), o histórico registra resultado inconclusivo.

Nas novas análises inconclusivas, o campo `diagnosis` permanece nulo. A orientação registra a classe mais provável, a pontuação e o limiar usado no processamento. O histórico e o PDF usam essa orientação sem recalcular previsões antigas.

O perfil de pré-processamento acompanha o modelo nos metadados ONNX. Modelos anteriores sem esse perfil usam o redimensionamento bilinear original. O diretório models/conilon está reservado para um modelo validado dessa espécie.

## Reproduzir a conversão

O worker usa apenas ONNX Runtime para executar o modelo. Para regenerar os pesos, use um ambiente Python separado na raiz do repositório:

```sh
python -m pip install -r scripts/requirements-export.txt
python scripts/export_arabica.py
```

O conversor verifica o SHA-256 dos pesos, a ordem das classes e a equivalência numérica com a implementação timm antes de substituir o arquivo. Ele aceita também uma imagem local como argumento para repetir a comparação com uma foto. Reinicie o worker após trocar o modelo.
