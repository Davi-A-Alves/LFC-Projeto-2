"""Testes: python -m unittest testes -v"""
import glob
import itertools
import json
import os
import unittest

from ap import AP, ErroAP, simular
from conversoes import ap_para_glc, glc_para_ap
from gerador import gerar_aleatorio, gerar_aleatorio_contando, gerar_sistematico
from glc import ErroGramatica, ler_gramatica
from visual import para_dot

PASTA = os.path.dirname(os.path.abspath(__file__))

GRAMATICAS = [
    "S -> a S b | &",
    "S -> a S a | b S b | a | b | &",
    "S -> ( S ) S | &",
    "S -> A B\nA -> a A | a\nB -> b B | b",
    "S -> S a | b | &",
    "S -> S S | a | b",
    "S -> a S b S | b S a S | &",
]


def todas_cadeias(alfabeto, ate):
    for n in range(ate + 1):
        for tupla in itertools.product(alfabeto, repeat=n):
            yield "".join(tupla)


def exemplo(nome):
    with open(os.path.join(PASTA, "exemplos", nome + ".json"), encoding="utf-8") as f:
        return AP.de_json(json.load(f))


class TestGramatica(unittest.TestCase):
    def test_leitura(self):
        g = ler_gramatica("S -> a S b | &")
        self.assertEqual(g.inicial, "S")
        self.assertEqual(g.regras["S"], [("a", "S", "b"), ()])
        self.assertEqual(g.terminais, {"a", "b"})

    def test_simbolos_colados(self):
        self.assertEqual(ler_gramatica("S -> aSb | ε").regras["S"], [("a", "S", "b"), ()])

    def test_para_texto_volta(self):
        g = ler_gramatica("S -> a S b | &")
        self.assertEqual(ler_gramatica(g.para_texto()).regras, g.regras)

    def test_seta_unicode_e_vazios(self):
        for texto in ["S → aSb | ε", "S -> aSb | λ", "S → aSb | epsilon", "S -> aSb | &",
                      "S -> aSb | EPSILON"]:
            self.assertEqual(ler_gramatica(texto).regras["S"], [("a", "S", "b"), ()], texto)

    def test_erros(self):
        for texto, trecho in [
            ("", "vazia"),
            ("S a b", "->"),
            ("s -> a", "maiúscula"),
            ("S -> a |", "vazia"),
            ("S -> a A", "O não terminal A aparece em uma regra, mas não tem produção."),
            ("S -> a | | b", "ε"),
            ("S -> a & b", "sozinho"),
        ]:
            with self.assertRaises(ErroGramatica, msg=texto) as c:
                ler_gramatica(texto)
            self.assertIn(trecho, str(c.exception))


class TestAP(unittest.TestCase):
    def test_simulacao_an_bn(self):
        ap = exemplo("an_bn")
        ok = simular(ap, "aabb")
        self.assertTrue(ok["aceito"])
        self.assertIsNone(ok["passos"][0]["transicao"])
        self.assertEqual(ok["passos"][-1]["estado"], "q3")
        self.assertEqual(ok["passos"][-1]["restante"], "")
        self.assertFalse(simular(ap, "aab")["aceito"])
        self.assertFalse(simular(ap, "ba")["aceito"])

    def test_rotulo(self):
        passo = simular(exemplo("an_bn"), "ab")["passos"][1]
        self.assertEqual(passo["transicao"], "q0 --ε,ε→$--> q1")

    def test_rejeicao_mostra_caminho_mais_longo(self):
        sim = simular(exemplo("an_bn"), "aab")
        self.assertFalse(sim["aceito"])
        self.assertEqual(sim["passos"][-1]["restante"], "")

    def test_limite(self):
        ap = AP.de_json({"estados": ["q"], "alfabeto": ["a"], "alfabeto_pilha": ["X"],
                         "inicial": "q", "finais": [],
                         "transicoes": [{"de": "q", "le": "", "desempilha": "",
                                         "empilha": "X", "para": "q"}]})
        sim = simular(ap, "a", limite=100)
        self.assertFalse(sim["aceito"])
        self.assertEqual(sim["configuracoes_exploradas"], 100)

    def test_json_ida_e_volta(self):
        ap = exemplo("palindromo_par")
        self.assertEqual(AP.de_json(ap.para_json()).para_json(), ap.para_json())

    def test_erros_de_validacao(self):
        base = exemplo("an_bn").para_json()
        casos = [
            ("inicial", "zz"),
            ("finais", ["zz"]),
            ("transicoes", [{"de": "q0", "le": "c", "desempilha": "", "empilha": "",
                             "para": "q1"}]),
            ("transicoes", [{"de": "q0", "le": "", "desempilha": "", "empilha": "Z",
                             "para": "q1"}]),
        ]
        for chave, valor in casos:
            dados = dict(base)
            dados[chave] = valor
            with self.assertRaises(ErroAP):
                AP.de_json(dados)
        with self.assertRaises(ErroAP):
            AP.de_json({"estados": []})

    def test_dot(self):
        dot = para_dot(exemplo("an_bn"))
        self.assertIn("rankdir=LR", dot)
        self.assertIn('"q3" [shape=doublecircle]', dot)
        self.assertIn('__inicio -> "q0"', dot)
        self.assertIn("ε,ε→$", dot)


class TestGerador(unittest.TestCase):
    def test_an_bn(self):
        g = ler_gramatica("S -> a S b | &")
        cadeias, derivacoes = gerar_sistematico(g, 10, 6)
        self.assertEqual(cadeias, ["", "ab", "aabb", "aaabbb"])
        self.assertEqual(derivacoes[1], ["S", "aSb", "ab"])
        self.assertEqual(derivacoes[0], ["S", "ε"])

    def test_sem_repeticao_e_quantidade(self):
        g = ler_gramatica("S -> S S | a | b")
        cadeias, _ = gerar_sistematico(g, 15, 5)
        self.assertEqual(len(cadeias), len(set(cadeias)))
        self.assertEqual(len(cadeias), 15)

    def test_aleatorio_pertence_a_linguagem(self):
        g = ler_gramatica("S -> a S b | &")
        cadeias, derivacoes = gerar_aleatorio(g, 5, 4)
        self.assertTrue(cadeias)
        for c in cadeias:
            n = len(c) // 2
            self.assertEqual(c, "a" * n + "b" * n)
        self.assertEqual(len(cadeias), len(derivacoes))

    def test_aleatorio_conta_interrompidas(self):
        g = ler_gramatica("S -> a S | &")
        _, _, curtas = gerar_aleatorio_contando(g, 5, 0)
        self.assertGreater(curtas, 0)
        _, _, folgado = gerar_aleatorio_contando(g, 5, 1000)
        self.assertEqual(folgado, 0)


class TestEquivalencia(unittest.TestCase):
    def test_glc_para_ap(self):
        for texto in GRAMATICAS:
            g = ler_gramatica(texto)
            ap = glc_para_ap(g)
            gerado, _ = gerar_sistematico(g, 10**6, 6)
            gerado = set(gerado)
            for cadeia in todas_cadeias(sorted(g.terminais), 6):
                # pilha limitada: as gramáticas de teste não precisam de mais
                aceito = simular(ap, cadeia, limite=300000, max_pilha=16)["aceito"]
                self.assertEqual(aceito, cadeia in gerado,
                                 f"{texto!r} cadeia {cadeia!r}")

    def test_ap_para_glc(self):
        arquivos = sorted(glob.glob(os.path.join(PASTA, "exemplos", "*.json")))
        self.assertGreaterEqual(len(arquivos), 4)
        for caminho in arquivos:
            nome = os.path.basename(caminho)[:-5]
            ap = exemplo(nome)
            g = ap_para_glc(ap)
            # A GLC de Sipser tem muitas variáveis anuláveis; tirar as regras ε
            # só ajuda o gerador a podar. A cadeia vazia é tratada à parte.
            sem_eps, vazia = g.remover_epsilon()
            gerado, _ = gerar_sistematico(sem_eps, 10**6, 6)
            gerado = set(gerado) | ({""} if vazia else set())
            for cadeia in todas_cadeias(ap.alfabeto, 6):
                self.assertEqual(simular(ap, cadeia)["aceito"], cadeia in gerado,
                                 f"{nome} cadeia {cadeia!r}")

    def test_ap_com_empilha_cadeia(self):
        g = ap_para_glc(exemplo("an_b2n"))
        sem_eps, vazia = g.remover_epsilon()
        gerado, _ = gerar_sistematico(sem_eps, 1000, 9)
        self.assertEqual(set(gerado) | ({""} if vazia else set()),
                         {"a" * n + "b" * (2 * n) for n in range(4)})

    def test_variavel_inicial_do_contrato(self):
        g = ap_para_glc(exemplo("an_bn"))
        self.assertTrue(g.inicial.startswith("A_"))
        self.assertTrue(g.para_texto().startswith(g.inicial + " ->"))


if __name__ == "__main__":
    unittest.main()
