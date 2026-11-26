"""Inferência local via Ollama com streaming NDJSON."""
import argparse
import json
import sys
import time
from pathlib import Path

import requests


URL = "http://localhost:11434/api/generate"
MODELO = "qwen2.5-coder:1.5b"
PROMPT = (
    "Implemente Bubble Sort em C11. Retorne um único bloco de código C "
    "com a função void bubble_sort(int *v, int n) e comentários em português. "
    "Ordene em ordem crescente, preserve duplicatas e encerre cedo se "
    "uma passada não fizer trocas. A função deve aceitar n=0 e n=1 sem "
    "acessar posições inválidas. Não inclua main."
)


def gerar(modelo, prompt, temperatura, top_p, num_predict, seed):
    payload = {
        "model": modelo,
        "prompt": prompt,
        "options": {
            "temperature": temperatura,
            "top_p": top_p,
            "num_predict": num_predict,
            "seed": seed,
        },
        "stream": True,
    }
    partes = []
    inicio = time.perf_counter()
    with requests.Session() as sessao:
        # Impede que proxies do ambiente recebam prompts locais.
        sessao.trust_env = False
        with sessao.post(URL, json=payload, stream=True, timeout=(5, 300)) as resposta:
            if not resposta.ok:
                raise RuntimeError(f"HTTP {resposta.status_code}: {resposta.text}")
            for linha in resposta.iter_lines():
                if not linha:
                    continue
                evento = json.loads(linha.decode("utf-8"))
                if evento.get("error"):
                    raise RuntimeError(evento["error"])
                trecho = evento.get("response", "")
                partes.append(trecho)
                print(trecho, end="", flush=True)
                if evento.get("done"):
                    print(flush=True)
                    return "".join(partes), {
                        "tokens": evento.get("eval_count"),
                        "motivo": evento.get("done_reason"),
                        "segundos": round(time.perf_counter() - inicio, 3),
                    }
    raise RuntimeError("Fluxo encerrado antes do evento done.")


def adicionar_opcoes(parser):
    parser.add_argument("--model", default=MODELO)
    parser.add_argument("--prompt", default=PROMPT)
    parser.add_argument("--top-p", type=float, default=0.95)
    parser.add_argument("--num-predict", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)


def validar_opcoes(parser, args):
    if not 0 < args.top_p <= 1:
        parser.error("--top-p deve estar no intervalo (0, 1].")
    if args.num_predict <= 0:
        parser.error("--num-predict deve ser positivo.")
    if not args.model.strip() or not args.prompt.strip():
        parser.error("Modelo e prompt devem ser preenchidos.")


def salvar_txt(destino, texto):
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    adicionar_opcoes(parser)
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--output", type=Path, default=Path("resultados/resposta.txt"))
    args = parser.parse_args()
    validar_opcoes(parser, args)
    if not 0 <= args.temperature <= 2:
        parser.error("--temperature deve estar no intervalo [0, 2].")
    try:
        texto, metricas = gerar(
            args.model, args.prompt, args.temperature, args.top_p,
            args.num_predict, args.seed
        )
        salvar_txt(args.output, texto)
    except (requests.RequestException, ValueError, RuntimeError, OSError) as erro:
        print(f"\nFalha na inferência local: {erro}", file=sys.stderr)
        return 1
    print(f"Resposta salva em {args.output} | tokens: {metricas['tokens']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
