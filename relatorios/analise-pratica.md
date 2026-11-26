# Análise prática de inferência local

O experimento foi executado em 26 de novembro de 2026 com o Ollama 0.6.8 no Linux. Usei o [Qwen2.5-Coder 1.5B](https://ollama.com/library/qwen2.5-coder:1.5b) por ser um modelo voltado a código que permite repetir a geração em CPU com menos memória. O Ollama carregou os pesos em formato GGUF V3, com quantização Q4_K_M. Após baixar o modelo, executei o servidor e o cliente em um ambiente de rede isolado que dispunha apenas da interface de loopback. Assim, as gerações ocorreram pelo endpoint local, sem conexão com a internet.

As seis respostas originais, o prompt e as métricas estão no [registro da execução](../resultados/execucao-local/registro.md). Mantive Top-P em 0,95, o limite em 512 tokens e as sementes 42 e 43 em cada cenário. A configuração variada entre cenários foi a temperatura.

## Comparação das respostas

Extraí o bloco C de cada resposta e compilei com GCC 14 no modo C11. Testei a função com vetor vazio, unitário, ordenado, inverso e com duplicatas. Nas respostas que incluíram uma função main de exemplo, renomeei esse símbolo durante a compilação para usar o mesmo programa de teste em todas as funções. As saídas originais foram preservadas.

| Cenário | Semente | Compilação e execução | Aderência ao prompt |
| --- | ---: | --- | --- |
| A · T=0,0 | 42 | Compilou e passou nos cinco casos | Implementou o encerramento antecipado e incluiu texto após o bloco C |
| A · T=0,0 | 43 | Compilou e passou nos cinco casos | Manteve a mesma lógica, com diferenças em um comentário e no texto após o bloco C |
| B · T=0,9 | 42 | Compilou e passou nos cinco casos | Incluiu main, imprimiu o número de cada passada e atingiu o limite durante a explicação |
| B · T=0,9 | 43 | Compilou e passou nos cinco casos | Entregou a função pedida em um único bloco C, com comentários e sem main |
| C · T=1,5 | 42 | Compilou e passou nos cinco casos | Incluiu main e atingiu o limite durante a explicação |
| C · T=1,5 | 43 | Compilou, mas falhou no caso inverso | Acrescentou funções auxiliares e usou um limite incorreto no laço interno |

### Interpretação

No cenário A, a seleção gulosa era a configuração esperada para obter respostas iguais. As duas saídas tiveram a mesma lógica de ordenação, mas variaram em um comentário e na explicação, com 245 e 253 tokens. A primeira chamada também incluiu o carregamento inicial do modelo. O ensaio não isola a origem da variação textual, e a identidade integral das respostas não se confirmou nessa execução.

No cenário B, a mesma temperatura produziu a resposta mais fiel ao formato com a semente 43 e uma resposta com main, mensagens no terminal e explicação incompleta com a semente 42. A versão com explicação ainda misturou idiomas e descreveu a troca como se bastasse que os valores fossem diferentes, embora o código use corretamente a comparação `>`. As duas funções ordenaram os vetores de teste. Isso mostra que a aderência ao formato e a correção do algoritmo podem variar de forma independente.

No cenário C, o erro da semente 43 ocorreu em `j < n-i-1` com o laço externo começando em `i=1`. Na primeira passada de um vetor com três elementos, o laço compara apenas as duas primeiras posições. Com `[3, 2, 1]`, a função retorna `[2, 3, 1]`. O trecho compilou e terminou normalmente na API, de modo que a falha é lógica, sem relação com o limite de tokens. A semente 42 ainda produziu uma função correta, embora tenha incluído código e explicação extras. Com duas respostas por temperatura, o experimento descreve o que aconteceu nessas amostras. Uma estimativa da frequência de falhas exigiria mais execuções.

A execução avulsa também foi verificada no ambiente isolado com `--top-p 0.75 --num-predict 16` e um caminho de saída explícito. O cliente exibiu os fragmentos e gravou o mesmo texto em UTF-8, enquanto o Ollama registrou 12 tokens gerados.
