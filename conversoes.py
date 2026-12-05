"""Conversões GLC <-> AP (Sipser, seção 2.2).

glc_para_ap (Lema 2.21): estados q_inicio, q_laco, q_aceita. Empilha S$.
  No laço: regra A -> w desempilha A e empilha w; terminal a lê a e
  desempilha a; ao ver $ no topo vai para q_aceita.

ap_para_glc (Lema 2.27): primeiro normaliza o AP (um só estado final, pilha
  vazia ao aceitar, cada transição ou só empilha ou só desempilha), depois
  cria variáveis A_pq (de p a q com pilha igual no início e no fim) e as
  3 famílias de regras:
    A_pp -> ε
    A_pq -> A_pr A_rq
    A_pq -> a A_rs b   (p empilha u lendo a; s desempilha u lendo b)
  No fim remove variáveis inúteis para a gramática ficar legível.
"""
from ap import AP, ErroAP, Transicao
from glc import ErroGramatica, Gramatica


def _simbolo_livre(usados, candidatos="$#@%!&*"):
    for c in candidatos:
        if c not in usados:
            return c
    for codigo in range(33, 127):
        if chr(codigo) not in usados:
            return chr(codigo)
    raise ErroGramatica("Não há símbolo livre para o marcador de fundo da pilha.")


def glc_para_ap(g):
    """Constrói o AP equivalente à gramática (Lema 2.21)."""
    simbolos = g.variaveis | g.terminais
    if any(len(s) != 1 for s in simbolos):
        raise ErroGramatica("Só há conversão para símbolos de um caractere.")
    fundo = _simbolo_livre(simbolos)
    inicio, laco, aceita = "q_inicio", "q_laco", "q_aceita"
    transicoes = [Transicao(inicio, "", "", g.inicial + fundo, laco)]
    for cabeca, corpos in g.regras.items():
        for corpo in corpos:
            transicoes.append(Transicao(laco, "", cabeca, "".join(corpo), laco))
    for a in sorted(g.terminais):
        transicoes.append(Transicao(laco, a, a, "", laco))
    transicoes.append(Transicao(laco, "", fundo, "", aceita))
    return AP([inicio, laco, aceita], sorted(g.terminais),
              sorted(g.variaveis) + sorted(g.terminais) + [fundo],
              inicio, [aceita], transicoes)


def _nome_novo(usados, base):
    nome = base
    i = 1
    while nome in usados:
        i += 1
        nome = f"{base}{i}"
    usados.add(nome)
    return nome


def normalizar(ap):
    """Deixa o AP na forma exigida pelo Lema 2.27."""
    usados = set(ap.estados)
    marcador = _simbolo_livre(set(ap.alfabeto_pilha))
    novo_inicio = _nome_novo(usados, "q_ini")
    dreno = _nome_novo(usados, "q_dren")
    fim = _nome_novo(usados, "q_fim")
    estados = [novo_inicio] + list(ap.estados) + [dreno, fim]
    bruto = [Transicao(novo_inicio, "", "", marcador, ap.inicial)]
    for f in ap.finais:
        bruto.append(Transicao(f, "", "", "", dreno))
    for x in ap.alfabeto_pilha:
        bruto.append(Transicao(dreno, "", x, "", dreno))
    bruto.append(Transicao(dreno, "", marcador, "", fim))
    bruto += ap.transicoes

    transicoes = []
    contador = 0
    for t in bruto:
        operacoes = []
        if t.desempilha:
            operacoes.append(("pop", t.desempilha))
        for c in reversed(t.empilha):
            operacoes.append(("push", c))
        if not operacoes:  # nada a fazer: empilha e desempilha um símbolo
            operacoes = [("push", marcador), ("pop", marcador)]
        atual = t.de
        for i, (tipo, simbolo) in enumerate(operacoes):
            if i == len(operacoes) - 1:
                proximo = t.para
            else:
                contador += 1
                proximo = _nome_novo(usados, f"t{contador}")
                estados.append(proximo)
            transicoes.append(Transicao(
                atual, t.le if i == 0 else "",
                simbolo if tipo == "pop" else "",
                simbolo if tipo == "push" else "", proximo))
            atual = proximo
    return AP(estados, ap.alfabeto, list(ap.alfabeto_pilha) + [marcador],
              novo_inicio, [fim], transicoes)


def ap_para_glc(ap):
    """Constrói a GLC equivalente ao AP (Lema 2.27) e remove regras inúteis."""
    n = normalizar(ap)
    if len(n.estados) > 60:
        raise ErroAP("Autômato grande demais para a conversão "
                     "(mais de 60 estados após a normalização).")
    pares = [(p, q) for p in n.estados for q in n.estados]
    nomes = {(p, q): f"A_{p}{q}" for p, q in pares}
    if len(set(nomes.values())) != len(nomes):
        nomes = {(p, q): f"A_{p}_{q}" for p, q in pares}
    regras = {nomes[par]: [] for par in pares}

    def adicionar(cabeca, corpo):
        if corpo not in regras[cabeca]:
            regras[cabeca].append(corpo)

    for p in n.estados:
        adicionar(nomes[(p, p)], ())
    for p, q in pares:
        for r in n.estados:
            adicionar(nomes[(p, q)], (nomes[(p, r)], nomes[(r, q)]))
    empilhas = [t for t in n.transicoes if t.empilha]
    desempilhas = [t for t in n.transicoes if t.desempilha]
    for e in empilhas:
        for d in desempilhas:
            if e.empilha != d.desempilha:
                continue
            corpo = (((e.le,) if e.le else ()) + (nomes[(e.para, d.de)],)
                     + ((d.le,) if d.le else ()))
            adicionar(nomes[(e.de, d.para)], corpo)
    g = Gramatica(set(nomes.values()), set(n.alfabeto), regras,
                  nomes[(n.inicial, n.finais[0])])
    return g.remover_inuteis()
