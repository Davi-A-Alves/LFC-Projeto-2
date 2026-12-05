"""Gramática livre de contexto (GLC): classe, leitura de texto e limpeza.

Formato do texto: uma regra por linha, `->` ou `→` separa cabeça e corpo, `|`
separa alternativas. Cada caractere (fora espaços) é um símbolo. Variável =
letra maiúscula. `ε`, `λ`, `epsilon` ou `&` sozinho = cadeia vazia. A primeira
cabeça é a inicial.

Cada corpo é uma tupla de símbolos; a tupla vazia `()` é a cadeia vazia.
"""


class ErroGramatica(ValueError):
    """Erro de sintaxe ou de consistência na gramática."""


class Gramatica:
    def __init__(self, variaveis, terminais, regras, inicial):
        self.variaveis = set(variaveis)
        self.terminais = set(terminais)
        self.regras = regras  # dict: cabeça -> lista de corpos (tuplas)
        self.inicial = inicial

    def num_regras(self):
        """Total de alternativas (corpos) da gramática."""
        return sum(len(corpos) for corpos in self.regras.values())

    def para_texto(self):
        """Devolve a gramática no mesmo formato aceito por ler_gramatica."""
        cabecas = [self.inicial] + [v for v in self.regras if v != self.inicial]
        linhas = []
        for cabeca in cabecas:
            corpos = self.regras.get(cabeca, [])
            if not corpos:
                linhas.append(f"{cabeca} -> ∅")
                continue
            partes = [" ".join(c) if c else "ε" for c in corpos]
            linhas.append(f"{cabeca} -> " + " | ".join(partes))
        return "\n".join(linhas)

    def anulaveis(self):
        """Conjunto de variáveis que derivam a cadeia vazia."""
        anul = set()
        mudou = True
        while mudou:
            mudou = False
            for cabeca, corpos in self.regras.items():
                if cabeca in anul:
                    continue
                if any(all(s in anul for s in corpo) for corpo in corpos):
                    anul.add(cabeca)
                    mudou = True
        return anul

    def geradoras(self):
        """Variáveis que derivam alguma cadeia só de terminais."""
        ger = set()
        mudou = True
        while mudou:
            mudou = False
            for cabeca, corpos in self.regras.items():
                if cabeca in ger:
                    continue
                for corpo in corpos:
                    if all(s not in self.variaveis or s in ger for s in corpo):
                        ger.add(cabeca)
                        mudou = True
                        break
        return ger

    def remover_inuteis(self):
        """Remove variáveis que não geram terminais e as inalcançáveis."""
        ger = self.geradoras()
        regras = {}
        for cabeca, corpos in self.regras.items():
            if cabeca not in ger:
                continue
            validos = [c for c in corpos
                       if all(s not in self.variaveis or s in ger for s in c)]
            if validos:
                regras[cabeca] = validos
        if self.inicial not in regras:
            return Gramatica({self.inicial}, set(), {self.inicial: []}, self.inicial)
        alcancadas = {self.inicial}
        fila = [self.inicial]
        while fila:
            for corpo in regras.get(fila.pop(), []):
                for s in corpo:
                    if s in self.variaveis and s not in alcancadas:
                        alcancadas.add(s)
                        fila.append(s)
        regras = {v: c for v, c in regras.items() if v in alcancadas}
        terminais = {s for cs in regras.values() for c in cs for s in c
                     if s not in self.variaveis}
        return Gramatica(alcancadas, terminais, regras, self.inicial)

    def remover_epsilon(self):
        """Devolve (gramática sem regras ε, inicial_anulável).

        A nova gramática gera a linguagem original menos a cadeia vazia.
        """
        anul = self.anulaveis()
        regras = {}
        for cabeca, corpos in self.regras.items():
            novos = []
            for corpo in corpos:
                variantes = [()]
                for s in corpo:
                    proximas = [v + (s,) for v in variantes]
                    if s in anul:
                        proximas += variantes
                    variantes = proximas
                for v in variantes:
                    if v and v not in novos:
                        novos.append(v)
            regras[cabeca] = novos
        g = Gramatica(self.variaveis, self.terminais, regras, self.inicial)
        return g, self.inicial in anul


VAZIOS = ("&", "ε", "λ", "epsilon")


def _separar_regra(linha):
    for seta in ("->", "→"):
        if seta in linha:
            cabeca, corpo = linha.split(seta, 1)
            return cabeca.strip(), corpo
    return None, None


def ler_gramatica(texto):
    """Lê o texto da gramática; levanta ErroGramatica se estiver inválido."""
    regras = {}
    inicial = None
    linhas_uso = {}
    for numero, linha in enumerate(texto.splitlines(), start=1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        cabeca, corpo = _separar_regra(linha)
        if cabeca is None:
            raise ErroGramatica(f"Linha {numero}: falta '->' separando cabeça e corpo.")
        if len(cabeca) != 1 or not cabeca.isupper():
            raise ErroGramatica(
                f"Linha {numero}: a cabeça '{cabeca}' deve ser uma única letra maiúscula.")
        if "->" in corpo or "→" in corpo:
            raise ErroGramatica(f"Linha {numero}: há mais de um '->' na regra.")
        if inicial is None:
            inicial = cabeca
        lista = regras.setdefault(cabeca, [])
        for alternativa in corpo.split("|"):
            alternativa = alternativa.strip()
            if alternativa == "":
                raise ErroGramatica(
                    f"Linha {numero}: alternativa vazia; escreva ε para a cadeia vazia.")
            if alternativa.lower() in VAZIOS:
                simbolos = ()
            else:
                simbolos = tuple(c for c in alternativa if not c.isspace())
                if any(v in simbolos for v in ("&", "ε", "λ")):
                    raise ErroGramatica(
                        f"Linha {numero}: & ou ε (ou λ, epsilon) só pode aparecer sozinho na alternativa.")
            for s in simbolos:
                linhas_uso.setdefault(s, numero)
            if simbolos not in lista:
                lista.append(simbolos)
    if inicial is None:
        raise ErroGramatica("A gramática está vazia.")
    variaveis = set(regras)
    for corpo in [c for cs in regras.values() for c in cs]:
        for s in corpo:
            if s.isupper():
                variaveis.add(s)
    for v in sorted(variaveis):
        if v not in regras:
            raise ErroGramatica(
                f"O não terminal {v} aparece em uma regra, mas não tem produção.")
    terminais = {s for cs in regras.values() for c in cs for s in c
                 if s not in variaveis}
    return Gramatica(variaveis, terminais, regras, inicial)
