"""Geração de cadeias de uma GLC.

Sistemático: busca em largura sobre formas sentenciais, sempre expandindo a
variável mais à esquerda. Descarta formas que já têm terminais demais (cada
variável não anulável ainda vai render pelo menos 1 terminal).

Aleatório: sorteia produções; passado o limite de profundidade, escolhe a
produção que mais aproxima de terminais (menor "altura"), para sempre terminar.
"""
import random
from collections import deque

INFINITO = float("inf")


def _texto_forma(forma, g):
    if not forma:
        return "ε"
    largos = any(len(s) > 1 for s in g.variaveis | g.terminais)
    return (" " if largos else "").join(forma)


def _cadeia(forma, g):
    largos = any(len(s) > 1 for s in g.terminais)
    return (" " if largos else "").join(forma)


def _primeira_variavel(forma, g):
    for i, s in enumerate(forma):
        if s in g.variaveis:
            return i
    return None


def gerar_sistematico(g, quantidade, max_tamanho, limite_formas=50000):
    """Devolve (cadeias, derivacoes) em ordem de descoberta (largura)."""
    anul = g.anulaveis()
    inicio = (g.inicial,)
    pai = {inicio: None}
    fila = deque([inicio])
    cadeias, derivacoes = [], []
    vistas = set()
    explorados = 0
    while fila and len(cadeias) < quantidade and explorados < limite_formas:
        forma = fila.popleft()
        explorados += 1
        pos = _primeira_variavel(forma, g)
        if pos is None:
            cadeia = _cadeia(forma, g)
            if cadeia in vistas:
                continue
            vistas.add(cadeia)
            caminho = []
            atual = forma
            while atual is not None:
                caminho.append(_texto_forma(atual, g))
                atual = pai[atual]
            cadeias.append(cadeia)
            derivacoes.append(caminho[::-1])
            continue
        for corpo in g.regras.get(forma[pos], []):
            nova = forma[:pos] + corpo + forma[pos + 1:]
            terminais = sum(1 for s in nova if s not in g.variaveis)
            pendentes = sum(1 for s in nova if s in g.variaveis and s not in anul)
            if terminais + pendentes > max_tamanho:
                continue
            if len(nova) > 2 * max_tamanho + 4 or nova in pai:
                continue
            pai[nova] = forma
            fila.append(nova)
    return cadeias, derivacoes


def _alturas(g):
    """Menor nº de passos para cada variável chegar a só terminais."""
    altura = {v: INFINITO for v in g.variaveis}
    for _ in range(len(g.variaveis) + 1):
        for v, corpos in g.regras.items():
            for corpo in corpos:
                custo = 1 + sum(altura[s] for s in corpo if s in g.variaveis)
                if custo < altura[v]:
                    altura[v] = custo
    return altura


def gerar_aleatorio(g, quantidade, max_profundidade):
    """Devolve (cadeias, derivacoes) sorteadas, sem repetir cadeias."""
    cadeias, derivacoes, _ = gerar_aleatorio_contando(g, quantidade, max_profundidade)
    return cadeias, derivacoes


def gerar_aleatorio_contando(g, quantidade, max_profundidade):
    """Como gerar_aleatorio, mas devolve também quantas tentativas estouraram
    o limite de profundidade (e precisaram ser encerradas à força)."""
    altura = _alturas(g)

    def custo(corpo):
        return sum(altura[s] for s in corpo if s in g.variaveis)

    cadeias, derivacoes = [], []
    vistas = set()
    interrompidas = 0
    if altura[g.inicial] == INFINITO:
        return cadeias, derivacoes, interrompidas
    for _ in range(quantidade * 30 + 30):
        if len(cadeias) >= quantidade:
            break
        forma = (g.inicial,)
        derivacao = [_texto_forma(forma, g)]
        passos = 0
        while True:
            pos = _primeira_variavel(forma, g)
            if pos is None:
                break
            opcoes = [c for c in g.regras[forma[pos]] if custo(c) < INFINITO]
            if passos >= max_profundidade:
                corpo = min(opcoes, key=custo)
            else:
                corpo = random.choice(opcoes)
            forma = forma[:pos] + corpo + forma[pos + 1:]
            derivacao.append(_texto_forma(forma, g))
            passos += 1
        if passos > max_profundidade:
            interrompidas += 1
        cadeia = _cadeia(forma, g)
        if cadeia not in vistas:
            vistas.add(cadeia)
            cadeias.append(cadeia)
            derivacoes.append(derivacao)
    return cadeias, derivacoes, interrompidas
