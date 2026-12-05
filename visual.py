"""Desenho do AP em Graphviz (.dot).

Estados finais em círculo duplo, seta de entrada vinda de um ponto, e várias
transições entre o mesmo par de estados agrupadas num só rótulo (uma por
linha). O nome de cada nó é o nome do estado.
"""
from ap import texto_transicao


def _escapar(texto):
    return texto.replace("\\", "\\\\").replace('"', '\\"')


def para_dot(ap):
    linhas = [
        "digraph AP {",
        "  rankdir=LR;",
        '  bgcolor="transparent";',
        "  node [shape=circle];",
        '  __inicio [shape=point, label=""];',
    ]
    for estado in ap.estados:
        forma = "doublecircle" if estado in ap.finais else "circle"
        linhas.append(f'  "{_escapar(estado)}" [shape={forma}];')
    linhas.append(f'  __inicio -> "{_escapar(ap.inicial)}";')
    grupos = {}
    for t in ap.transicoes:
        grupos.setdefault((t.de, t.para), []).append(texto_transicao(t))
    for (de, para), textos in grupos.items():
        rotulo = "\\n".join(_escapar(x) for x in textos)
        linhas.append(f'  "{_escapar(de)}" -> "{_escapar(para)}" [label="{rotulo}"];')
    linhas.append("}")
    return "\n".join(linhas)
