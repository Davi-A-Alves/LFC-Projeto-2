"""Linha de comando do Projeto 2.

  python main.py glc2ap "S -> a S b | &" aabb
  python main.py ap2glc exemplos/an_bn.json
  python main.py gerar "S -> a S b | &" 10
"""
import argparse
import json
import sys

from ap import AP, ErroAP, simular
from conversoes import ap_para_glc, glc_para_ap
from gerador import gerar_sistematico
from glc import ErroGramatica, ler_gramatica


def comando_glc2ap(args):
    ap = glc_para_ap(ler_gramatica(args.gramatica))
    print(json.dumps(ap.para_json(), ensure_ascii=False, indent=2))
    if args.cadeia is not None:
        sim = simular(ap, args.cadeia)
        print(f"\nCadeia '{args.cadeia}': {'ACEITA' if sim['aceito'] else 'REJEITADA'}")
        for p in sim["passos"]:
            print(f"  {p['estado']:10} pilha={p['pilha'] or 'ε':8} "
                  f"restante={p['restante'] or 'ε':8} {p['transicao'] or ''}")


def comando_ap2glc(args):
    with open(args.arquivo, encoding="utf-8") as f:
        ap = AP.de_json(json.load(f))
    g = ap_para_glc(ap)
    print(g.para_texto())
    print(f"\n{g.num_regras()} regras; variável inicial {g.inicial}")


def comando_gerar(args):
    g = ler_gramatica(args.gramatica)
    cadeias, derivacoes = gerar_sistematico(g, args.quantidade, args.max_tamanho)
    for cadeia, derivacao in zip(cadeias, derivacoes):
        print(f"{cadeia or 'ε':12} {' => '.join(derivacao)}")


def main():
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="LFC - Projeto 2 (GLC e AP)")
    sub = parser.add_subparsers(dest="comando", required=True)
    p = sub.add_parser("glc2ap", help="converte GLC em AP e simula uma cadeia")
    p.add_argument("gramatica")
    p.add_argument("cadeia", nargs="?")
    p.set_defaults(funcao=comando_glc2ap)
    p = sub.add_parser("ap2glc", help="converte um AP (arquivo JSON) em GLC")
    p.add_argument("arquivo")
    p.set_defaults(funcao=comando_ap2glc)
    p = sub.add_parser("gerar", help="gera cadeias da gramática")
    p.add_argument("gramatica")
    p.add_argument("quantidade", type=int, nargs="?", default=10)
    p.add_argument("--max-tamanho", type=int, default=8)
    p.set_defaults(funcao=comando_gerar)
    args = parser.parse_args()
    try:
        args.funcao(args)
    except (ErroGramatica, ErroAP, OSError, json.JSONDecodeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
