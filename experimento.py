"""Compara três temperaturas com o mesmo prompt e duas sementes por cenário."""
import argparse
from datetime import datetime
from pathlib import Path
import sys

import requests

from inferencia import adicionar_opcoes, gerar, salvar_txt, validar_opcoes


CENARIOS = {"A": 0.0, "B": 0.9, "C": 1.5}


def executar(args, pasta):
    linhas = [
        "# Registro do experimento",
        "",
        f"- Data e hora local: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- Modelo: `{args.model}`",
        f"- Top-P: {args.top_p}",
        f"- Limite de tokens: {args.num_predict}",
        f"- Sementes por cenário: {args.seed} e {args.seed + 1}",
        "",
        "## Prompt",
        "",
        args.prompt,
        "",
        "| Cenário | Temperatura | Semente | Tokens | Duração (s) | Motivo de parada | Resposta |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    comparacao = []
    for cenario, temperatura in CENARIOS.items():
        respostas = []
        motivos = []
        for numero, seed in enumerate((args.seed, args.seed + 1), start=1):
            print(f"\n--- Cenário {cenario} · T={temperatura} · semente {seed} ---")
            texto, metricas = gerar(
                args.model, args.prompt, temperatura, args.top_p, args.num_predict, seed
            )
            nome = f"cenario_{cenario}_{numero}.txt"
            salvar_txt(pasta / nome, texto)
            respostas.append(texto)
            motivos.append(metricas["motivo"])
            linhas.append(
                f"| {cenario} | {temperatura} | {seed} | {metricas['tokens']} | "
                f"{metricas['segundos']} | {metricas['motivo']} | [{nome}]({nome}) |"
            )
        descricao = "idênticas" if respostas[0] == respostas[1] else "diferentes"
        nota_limite = (
            " Houve parada por limite de tokens. Verifique se a resposta ficou incompleta."
            if "length" in motivos else ""
        )
        comparacao.append(
            f"- Cenário {cenario} (T={temperatura}): as duas respostas foram "
            f"{descricao} na comparação textual.{nota_limite}"
        )
    linhas.extend([
        "", "## Observações sobre a execução", "", *comparacao, "",
        "A comparação textual mede variação entre sementes. A avaliação da lógica "
        "e da sintaxe deve ser feita nas respostas, usando os critérios em "
        "[protocolo.md](../../relatorios/protocolo.md).", "",
    ])
    salvar_txt(pasta / "registro.md", "\n".join(linhas))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    adicionar_opcoes(parser)
    args = parser.parse_args()
    validar_opcoes(parser, args)
    pasta = Path("resultados") / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    try:
        executar(args, pasta)
    except (requests.RequestException, ValueError, RuntimeError, OSError) as erro:
        print(f"\nExperimento interrompido: {erro}", file=sys.stderr)
        return 1
    print(f"Registro salvo em {pasta / 'registro.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
