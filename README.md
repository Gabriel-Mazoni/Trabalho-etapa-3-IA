# Trabalho da 3ª etapa de Inteligência Artificial

**Aluno** · Jose Gabriel Mazoni Val  
**Curso** · Ciência da Computação, UNIPAC Barbacena  
**Professor** · Felipe Roncalli de Paula Carneiro

O trabalho estuda a passagem das RNNs para os Transformers e testa a geração de código C com um modelo de linguagem local. A aplicação lê a resposta do Ollama em streaming e salva o texto gerado em UTF-8.

| Arquivo | Conteúdo |
| --- | --- |
| [relatorios/fundamentacao.md](relatorios/fundamentacao.md) | Relatório teórico sobre RNNs, Transformers, atenção e treinamento de LLMs |
| [relatorios/analise-pratica.md](relatorios/analise-pratica.md) | Análise dos resultados executados sem internet em CPU |
| [resultados/execucao-local/registro.md](resultados/execucao-local/registro.md) | Configuração, métricas e seis respostas em TXT |
| [relatorios/protocolo.md](relatorios/protocolo.md) | Método de comparação e critérios de avaliação |
| [inferencia.py](inferencia.py) | Cliente Python para o endpoint local de geração |
| [experimento.py](experimento.py) | Execução e registro dos cenários A, B e C |
| [requirements.txt](requirements.txt) | Dependência Python |

## Preparação

Instale o [Python 3.10 ou superior](https://www.python.org/downloads/) e o [Ollama](https://ollama.com/download). Abra o Ollama no Windows. Se o serviço estiver parado, rode `ollama serve` em outro terminal. Faça o download inicial do modelo e da dependência com acesso à internet.

No PowerShell, na pasta do projeto:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5-coder:1.5b
ollama show qwen2.5-coder:1.5b
```

No Linux ou macOS, use `python3 -m venv .venv` e troque `.\.venv\Scripts\python.exe` por `./.venv/bin/python`.

O `ollama show` exibe a quantização do modelo. Com o download concluído, a inferência pode ser executada com a internet desconectada. O cliente usa `http://localhost:11434/api/generate` e envia o prompt ao processo local. O Ollama seleciona CPU ou GPU conforme o suporte disponível. Use `ollama ps` enquanto o modelo estiver carregado para verificar o processador utilizado.

## Inferência individual

```powershell
.\.venv\Scripts\python.exe inferencia.py --temperature 0.9 --top-p 0.95 --num-predict 512 --output resultados/resposta.txt
```

O texto aparece no terminal à medida que os fragmentos chegam e é salvo no caminho informado após a mensagem de conclusão do Ollama. O programa também aceita `--model`, `--prompt` e `--seed`. Use `--help` para consultar os parâmetros.

## Repetição do experimento

```powershell
.\.venv\Scripts\python.exe experimento.py --top-p 0.95 --num-predict 512 --seed 42
```

O experimento usa temperaturas 0,0, 0,9 e 1,5, com duas sementes por cenário. Cada execução cria uma subpasta em `resultados/` com as seis respostas em TXT e o registro em Markdown.

Extraia o ZIP e use a pasta que contém este README como raiz do repositório. Os pesos do modelo são instalados pelo Ollama na máquina que executa o projeto.
