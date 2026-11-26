# De redes recorrentes a modelos de linguagem de grande escala

**Trabalho da 3ª etapa · Inteligência Artificial**  
UNIPAC Barbacena · Ciência da Computação  
Aluno: Jose Gabriel Mazoni Val  
Professor: Felipe Roncalli de Paula Carneiro

## 1. O gargalo sequencial das RNNs

Uma rede neural recorrente mantém um estado interno que resume o que já foi processado. Em uma RNN simples, o estado no instante t é dado por `h_t = tanh(W_x x_t + W_h h_(t-1) + b)`. Assim, mesmo com toda a frase carregada em memória, o cálculo de `h_t` tem de esperar o resultado de `h_(t-1)`. Essa dependência cria um caminho crítico que cresce de forma linear com o comprimento da sequência. Durante o treinamento, a retropropagação através do tempo também percorre essa cadeia de dependências no sentido inverso. LSTMs e GRUs melhoram o fluxo de informação em sequências longas, mas preservam a dependência entre estados consecutivos.

Uma GPU ainda pode paralelizar os produtos matriciais dentro de cada passo e processar exemplos diferentes em um lote. O gargalo está no eixo temporal de cada sequência. Com lotes pequenos ou estados estreitos, cada passo pode oferecer trabalho insuficiente para ocupar todas as unidades da GPU. O custo de lançar operações, sincronizar resultados e movimentar estados entre passos se repete ao longo da sequência. Lotes maiores, kernels fundidos e operações sobre todas as entradas conhecidas ajudam a aproveitar a GPU, mas a cadeia de estados recorrentes continua determinando o caminho crítico. [1]

## 2. A mudança introduzida pelo Transformer

Em 2017, Vaswani et al. apresentaram o Transformer para tradução automática. A arquitetura original usou camadas de atenção, redes feed-forward por posição e informações posicionais. Ao calcular a autoatenção, cada posição consulta as representações de outras posições da própria sequência. As representações que entram em uma camada estão disponíveis juntas, então a camada calcula as relações entre posições por operações matriciais que a GPU consegue executar em paralelo. Cada camada ainda depende da camada anterior. A codificação posicional acrescenta informação de ordem às representações. [1]

Em um modelo causal, uma máscara impede que uma posição use tokens futuros. No treinamento, todos os tokens do exemplo já são conhecidos, então a máscara permite calcular as previsões de várias posições em paralelo sem revelar as respostas futuras. Na geração, o próximo token depende dos tokens efetivamente gerados, de modo que a decodificação continua autorregressiva. O cache de chaves e valores evita recalcular essas projeções para todo o prefixo a cada passo. A atenção densa padrão calcula relações entre pares de posições, com custo quadrático no comprimento da sequência para a parte de atenção. Portanto, o ganho de paralelismo vem acompanhado de um custo relevante em contextos longos. [1]

## 3. O papel de Query, Key e Value

Dada uma matriz de representações X, com uma linha por token, cada cabeça aprende três projeções lineares: `Q = X W_Q`, `K = X W_K` e `V = X W_V`. As matrizes de pesos são ajustadas durante o treinamento.

A **Query** da posição i codifica o tipo de informação que aquela posição procura. A **Key** da posição j fornece uma representação para medir a compatibilidade com a consulta. O produto escalar `q_i · k_j` dá a pontuação dessa relação. O **Value** da posição j carrega o vetor que será combinado com os demais valores. Assim, as chaves determinam os pesos junto com as consultas, enquanto os valores definem o conteúdo agregado.

A operação é `Attention(Q, K, V) = softmax(Q Kᵀ / √d_k + M) V`, em que `d_k` é a dimensão das chaves e consultas e M é a máscara, quando aplicável. A escala reduz a tendência de produtos escalares grandes saturarem o softmax. O softmax é aplicado sobre as chaves para cada consulta. Na atenção causal, posições futuras recebem pontuação efetiva de menos infinito e peso zero. O resultado para a posição i é uma soma ponderada dos vetores `v_j`. Cabeças diferentes podem aprender relações distintas. Em “O aluno entregou o trabalho porque ele terminou a pesquisa”, uma cabeça pode, por exemplo, dar peso à representação de “aluno” ao atualizar “ele”. [1]

## 4. As quatro etapas de construção de um LLM

### 4.1 Tokenização e embeddings

A tokenização converte texto em uma sequência de identificadores discretos. Uma família de tokenizadores baseada em BPE começa com unidades pequenas e aprende fusões sucessivas de pares frequentes. Isso permite representar palavras comuns com poucos tokens e decompor termos raros em partes reutilizáveis. Cada identificador seleciona uma linha de uma matriz de embeddings treinável. Essa linha é um vetor de alta dimensão que serve de entrada para a rede. Seu significado no contexto é desenvolvido ao longo das camadas. [2]

### 4.2 Pré-treinamento

Em um LLM causal, o pré-treinamento usa grandes coleções de texto, frequentemente com conteúdo da web, livros e código. Para cada posição, o modelo estima uma distribuição de probabilidade para o token seguinte e minimiza a entropia cruzada com o token observado. Os próprios textos fornecem os alvos do treinamento. Para prever bem, o modelo pode aprender padrões de sintaxe, fatos e regularidades em código. A metáfora do “papagaio” ilustra uma limitação: a fluência e a frequência de uma afirmação nos dados não são prova de que ela seja verdadeira. O objetivo de previsão recompensa continuações prováveis, que podem inclusive reproduzir erros presentes nos dados.

### 4.3 Ajuste fino supervisionado (SFT)

O modelo pré-treinado é ajustado com demonstrações curadas de instruções e respostas, incluindo diálogos com papéis de usuário e assistente. Na prática, a equipe prepara exemplos de tarefas, escolhe respostas desejáveis e treina o modelo a produzi-las quando condicionado à instrução. Em uma configuração comum, a perda do ajuste supervisionado é aplicada aos tokens das respostas do assistente. O SFT ensina padrões como responder diretamente à pergunta, formatar um trecho de código e manter um tom adequado. [3]

### 4.4 Alinhamento por preferências (RLHF e DPO)

No RLHF clássico de InstructGPT, avaliadores comparam respostas para uma mesma instrução. Essas comparações treinam um modelo de recompensa. Em seguida, o LLM gera novas respostas e uma etapa de aprendizado por reforço, por exemplo PPO, ajusta a política para receber recompensas maiores, com um termo que limita o afastamento em relação ao modelo de referência. O processo exige manter o treinamento da recompensa e a otimização por reforço. [3]

No DPO, o ajuste usa pares de respostas preferidas e rejeitadas e otimiza diretamente a diferença de suas log-probabilidades relativas a um modelo de referência fixo. A etapa de ajuste de preferências dispensa um modelo de recompensa explícito separado e o ciclo de PPO. Em ambas as abordagens, os critérios usados nos pares podem favorecer utilidade e respostas mais seguras. Os resultados dependem da cobertura e da qualidade das preferências registradas. [4]

## Referências

1. Vaswani et al. (2017). [Attention Is All You Need](https://arxiv.org/abs/1706.03762).
2. Sennrich, Haddow e Birch (2016). [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909).
3. Ouyang et al. (2022). [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155).
4. Rafailov et al. (2023). [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://arxiv.org/abs/2305.18290).
