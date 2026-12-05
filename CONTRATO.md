# Contrato da API (LFC – Projeto 2)

Back-end em Python (FastAPI, `api.py`, porta 8000). Front-end em `front-glc/` (Vite + React + TS, porta 5173).
Todas as respostas de erro de entrada: HTTP 400 com `{"detail": "mensagem em português"}`.

## Formato da gramática (texto)

Uma regra por linha, `->` (ou `→`) separa cabeça e corpo, `|` separa alternativas, símbolos separados
por espaço ou colados (cada caractere é um símbolo). Não-terminal = letra maiúscula.
Vazio = `ε`, `λ`, `epsilon` ou `&`, sozinho na alternativa. A cabeça da primeira regra é a variável inicial.

Erros (HTTP 400): alternativa vazia entre `|` (use ε); não-terminal usado no corpo sem regra
(`O não terminal X aparece em uma regra, mas não tem produção.`).

    S -> a S b | &
    S -> A B
    A -> a A | a

## Formato do autômato de pilha (JSON)

    {
      "estados": ["q0", "q1", "q2"],
      "alfabeto": ["a", "b"],
      "alfabeto_pilha": ["$", "A"],
      "inicial": "q0",
      "finais": ["q2"],
      "transicoes": [
        {"de": "q0", "le": "",  "desempilha": "",  "empilha": "$", "para": "q1"},
        {"de": "q1", "le": "a", "desempilha": "",  "empilha": "A", "para": "q1"}
      ]
    }

`""` = ε. Uma transição desempilha no máximo 1 símbolo. `empilha` pode ser uma cadeia
(o primeiro caractere fica no topo). Aceitação por estado final (como no Sipser).

## Endpoints

### `POST /glc-para-ap`
Corpo `{"gramatica": "S -> a S b | &", "cadeia": "aabb"}` →

    {"ap": <AP JSON>, "svg": "<svg ...>", "simulacao": <Simulacao>}

### `POST /ap-para-glc`
Corpo `{"ap": <AP JSON>}` →

    {"gramatica": "S -> ...\nA_pq -> ...", "num_regras": 12, "variavel_inicial": "A_q0q3"}

### `POST /simular`
Corpo `{"ap": <AP JSON>, "cadeia": "aabb"}` →

    {"svg": "<svg ...>", "simulacao": <Simulacao>}

`Simulacao`:

    {
      "aceito": true,
      "passos": [
        {"estado": "q0", "pilha": "",   "restante": "aabb", "transicao": null},
        {"estado": "q1", "pilha": "$",  "restante": "aabb", "transicao": "q0 --ε,ε→$--> q1"}
      ],
      "configuracoes_exploradas": 37
    }

`passos` = caminho de configurações até a aceitação (ou o caminho mais longo explorado, se rejeitar).
`pilha` é string com o topo no índice 0. A busca é em largura sobre configurações, com limite de
configurações (padrão 5000) para não travar com ε-ciclos.

### `POST /gerar`
Corpo `{"gramatica": "...", "modo": "aleatorio" | "sistematico", "quantidade": 10, "max_tamanho": 8}` →

    {"cadeias": ["", "ab", "aabb"], "derivacoes": [["S", "aSb", "ab"], ...], "interrompidas": 0}

`interrompidas` (inteiro, opcional para o cliente): no modo aleatório, quantas tentativas estouraram o
limite de profundidade e foram encerradas à força; no sistemático é sempre 0.

Sistemático: busca em largura nas formas sentenciais (derivação mais à esquerda), sem repetir cadeias,
até `quantidade` cadeias ou esgotar formas de tamanho ≤ `max_tamanho`. Aleatório: sorteia produções,
com limite de profundidade.

### `GET /health` → `{"status": "ok"}`
