"""Autômato com pilha (AP) e simulação.

Aceitação por estado final. `pilha` é uma string com o topo no índice 0.
Uma transição lê no máximo 1 símbolo, desempilha no máximo 1 e empilha uma
cadeia (o primeiro caractere fica no topo). "" = ε.

Simulação: busca em largura sobre configurações (estado, posição, pilha),
com ponteiro para o pai de cada configuração para reconstruir o caminho.
"""
from collections import deque
from typing import NamedTuple

LIMITE_ESTADOS = 60
LIMITE_TRANSICOES = 400


class ErroAP(ValueError):
    """Erro de formato ou de consistência no autômato de pilha."""


class Transicao(NamedTuple):
    de: str
    le: str
    desempilha: str
    empilha: str
    para: str


def texto_transicao(t):
    """Parte curta do rótulo: 'a,X→YZ' (ε para vazio)."""
    return f"{t.le or 'ε'},{t.desempilha or 'ε'}→{t.empilha or 'ε'}"


def rotulo_transicao(t):
    """Rótulo completo: 'q0 --a,X→YZ--> q1'."""
    return f"{t.de} --{texto_transicao(t)}--> {t.para}"


class AP:
    def __init__(self, estados, alfabeto, alfabeto_pilha, inicial, finais, transicoes):
        self.estados = list(estados)
        self.alfabeto = list(alfabeto)
        self.alfabeto_pilha = list(alfabeto_pilha)
        self.inicial = inicial
        self.finais = list(finais)
        self.transicoes = list(transicoes)

    @staticmethod
    def de_json(dados):
        """Constrói e valida um AP a partir de um dict; levanta ErroAP."""
        if not isinstance(dados, dict):
            raise ErroAP("O autômato deve ser um objeto JSON.")
        for chave in ("estados", "alfabeto", "alfabeto_pilha", "inicial",
                      "finais", "transicoes"):
            if chave not in dados:
                raise ErroAP(f"Falta o campo '{chave}' no autômato.")
        estados = dados["estados"]
        alfabeto = dados["alfabeto"]
        pilha = dados["alfabeto_pilha"]
        finais = dados["finais"]
        for nome in ("estados", "alfabeto", "alfabeto_pilha", "finais", "transicoes"):
            if not isinstance(dados[nome], list):
                raise ErroAP(f"O campo '{nome}' deve ser uma lista.")
        for nome, lista in (("estados", estados), ("alfabeto", alfabeto),
                            ("alfabeto_pilha", pilha), ("finais", finais)):
            if any(not isinstance(x, str) or x == "" for x in lista):
                raise ErroAP(f"O campo '{nome}' deve conter só textos não vazios.")
        if not estados:
            raise ErroAP("O autômato precisa de pelo menos um estado.")
        if len(estados) > LIMITE_ESTADOS:
            raise ErroAP(f"Estados demais (máximo {LIMITE_ESTADOS}).")
        if len(dados["transicoes"]) > LIMITE_TRANSICOES:
            raise ErroAP(f"Transições demais (máximo {LIMITE_TRANSICOES}).")
        if len(set(estados)) != len(estados):
            raise ErroAP("Há estados repetidos.")
        for s in alfabeto + pilha:
            if len(s) != 1:
                raise ErroAP(f"O símbolo '{s}' deve ter um único caractere.")
        inicial = dados["inicial"]
        if inicial not in estados:
            raise ErroAP(f"O estado inicial '{inicial}' não está em 'estados'.")
        for f in finais:
            if f not in estados:
                raise ErroAP(f"O estado final '{f}' não está em 'estados'.")
        transicoes = []
        for i, t in enumerate(dados["transicoes"], start=1):
            if not isinstance(t, dict):
                raise ErroAP(f"Transição {i}: deve ser um objeto.")
            for chave in ("de", "le", "desempilha", "empilha", "para"):
                if not isinstance(t.get(chave), str):
                    raise ErroAP(f"Transição {i}: campo '{chave}' ausente ou inválido.")
            tr = Transicao(t["de"], t["le"], t["desempilha"], t["empilha"], t["para"])
            for e in (tr.de, tr.para):
                if e not in estados:
                    raise ErroAP(f"Transição {i}: o estado '{e}' não existe.")
            if len(tr.le) > 1 or (tr.le and tr.le not in alfabeto):
                raise ErroAP(f"Transição {i}: '{tr.le}' não é um símbolo do alfabeto.")
            if len(tr.desempilha) > 1 or (tr.desempilha and tr.desempilha not in pilha):
                raise ErroAP(f"Transição {i}: '{tr.desempilha}' não é um símbolo da pilha.")
            for c in tr.empilha:
                if c not in pilha:
                    raise ErroAP(f"Transição {i}: '{c}' não está no alfabeto da pilha.")
            transicoes.append(tr)
        return AP(estados, alfabeto, pilha, inicial, finais, transicoes)

    def para_json(self):
        return {
            "estados": list(self.estados),
            "alfabeto": list(self.alfabeto),
            "alfabeto_pilha": list(self.alfabeto_pilha),
            "inicial": self.inicial,
            "finais": list(self.finais),
            "transicoes": [t._asdict() for t in self.transicoes],
        }


def _caminho(config, pai):
    """Reconstrói a lista de (configuração, transição) da raiz até config."""
    caminho = []
    while config is not None:
        anterior, transicao = pai[config]
        caminho.append((config, transicao))
        config = anterior
    caminho.reverse()
    return caminho


def simular(ap, cadeia, limite=5000, max_pilha=None):
    """Simula o AP sobre a cadeia (busca em largura). Devolve dict `Simulacao`.

    `max_pilha` (opcional) descarta configurações com pilha maior que isso.
    """
    por_estado = {}
    for t in ap.transicoes:
        por_estado.setdefault(t.de, []).append(t)
    inicio = (ap.inicial, 0, "")
    pai = {inicio: (None, None)}
    fila = deque([inicio])
    explorados = 0
    melhor = inicio
    final = None
    while fila and explorados < limite:
        config = fila.popleft()
        explorados += 1
        estado, pos, pilha = config
        if pos == len(cadeia) and estado in ap.finais:
            final = config
            break
        if pos > melhor[1]:
            melhor = config
        for t in por_estado.get(estado, []):
            if t.le and (pos >= len(cadeia) or cadeia[pos] != t.le):
                continue
            if t.desempilha and not pilha.startswith(t.desempilha):
                continue
            nova = (t.para, pos + (1 if t.le else 0),
                    t.empilha + pilha[len(t.desempilha):])
            if max_pilha is not None and len(nova[2]) > max_pilha:
                continue
            if nova not in pai:
                pai[nova] = (config, t)
                fila.append(nova)
    alvo = final if final is not None else melhor
    passos = []
    for (estado, pos, pilha), t in _caminho(alvo, pai):
        passos.append({
            "estado": estado,
            "pilha": pilha,
            "restante": cadeia[pos:],
            "transicao": rotulo_transicao(t) if t else None,
        })
    return {"aceito": final is not None, "passos": passos,
            "configuracoes_exploradas": explorados}
