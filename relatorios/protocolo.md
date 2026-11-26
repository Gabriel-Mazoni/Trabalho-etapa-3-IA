# Protocolo do experimento de temperatura

A tarefa pede uma função Bubble Sort em C11 com ordenação crescente, preservação de duplicatas e encerramento antecipado quando uma passada não fizer trocas. O código deve aceitar vetores vazios ou unitários e vir em um único bloco C, sem uma função main. O mesmo prompt é usado em todos os cenários.

| Cenário | Temperatura | Comportamento esperado |
| --- | ---: | --- |
| A | 0,0 | Seleção gulosa da opção mais provável. Espera-se igualdade textual entre sementes no mesmo ambiente. |
| B | 0,9 | Amostragem com Top-P permite variar a estrutura e os comentários, podendo manter a lógica. |
| C | 1,5 | A distribuição fica mais plana, o que aumenta a chance de escolhas menos prováveis. Erros de sintaxe, repetições ou instruções ignoradas são possibilidades a verificar. |

Para T > 0, as probabilidades são calculadas a partir dos logits divididos por T. O Top-P restringe a amostragem a um conjunto de tokens com massa de probabilidade acumulada suficiente. O limite `num_predict` pode interromper a resposta e é mantido constante. Use as sementes 42 e 43 em cada cenário. Variações de modelagem, versões e hardware podem afetar a reprodução em outra máquina.

## Critérios para leitura das respostas

1. Verifique se há um único bloco C completo, com a assinatura pedida, comentários em português e sem main.
2. Confira se os laços comparam elementos adjacentes dentro do vetor e encerram cedo quando não há trocas.
3. Confira se os casos vazio, unitário, ordenado, inverso e com duplicatas estão cobertos pela lógica. Na comparação, vale testar `[]`, `[7]`, `[1, 2, 3]`, `[3, 2, 1]` e `[3, -1, 3, 0]`.
4. Compare as respostas do mesmo cenário e os cenários entre si. Separe mudança de estilo de falha de lógica. Quando a parada for `length`, considere que a saída pode ter sido truncada pelo limite de geração.

Cada evento NDJSON da API pode carregar um fragmento da resposta. O cliente imprime os fragmentos imediatamente e obtém a contagem `eval_count` no evento final. A duração medida pelo cliente pode incluir o carregamento do modelo, especialmente na primeira execução.

Referência da API do Ollama: [Generate a response](https://docs.ollama.com/api/generate).

Referência sobre Top-P: Holtzman et al. (2020), [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751).
