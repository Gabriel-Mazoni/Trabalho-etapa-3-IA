# Registro do experimento

- Data e hora local: 2026-11-26T17:51:26-03:00
- Modelo: `qwen2.5-coder:1.5b`
- Top-P: 0.95
- Limite de tokens: 512
- Sementes por cenário: 42 e 43

## Prompt

Implemente Bubble Sort em C11. Retorne um único bloco de código C com a função void bubble_sort(int *v, int n) e comentários em português. Ordene em ordem crescente, preserve duplicatas e encerre cedo se uma passada não fizer trocas. A função deve aceitar n=0 e n=1 sem acessar posições inválidas. Não inclua main.

| Cenário | Temperatura | Semente | Tokens | Duração (s) | Motivo de parada | Resposta |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| A | 0.0 | 42 | 245 | 13.408 | stop | [cenario_A_1.txt](cenario_A_1.txt) |
| A | 0.0 | 43 | 253 | 6.192 | stop | [cenario_A_2.txt](cenario_A_2.txt) |
| B | 0.9 | 42 | 512 | 13.921 | length | [cenario_B_1.txt](cenario_B_1.txt) |
| B | 0.9 | 43 | 247 | 6.454 | stop | [cenario_B_2.txt](cenario_B_2.txt) |
| C | 1.5 | 42 | 512 | 12.17 | length | [cenario_C_1.txt](cenario_C_1.txt) |
| C | 1.5 | 43 | 422 | 9.285 | stop | [cenario_C_2.txt](cenario_C_2.txt) |

## Observações sobre a execução

- Cenário A (T=0.0): as duas respostas foram diferentes na comparação textual.
- Cenário B (T=0.9): as duas respostas foram diferentes na comparação textual. Houve parada por limite de tokens. Verifique se a resposta ficou incompleta.
- Cenário C (T=1.5): as duas respostas foram diferentes na comparação textual. Houve parada por limite de tokens. Verifique se a resposta ficou incompleta.

A comparação textual mede variação entre sementes. A avaliação da lógica e da sintaxe deve ser feita nas respostas, usando os critérios em [protocolo.md](../../relatorios/protocolo.md).
