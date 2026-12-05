# Gramáticas Livres de Contexto e Autômatos de Pilha (LFC – Projeto 2)

Aplicação com quatro ferramentas sobre a 2ª unidade da disciplina:

- **GLC → AP**: converte uma gramática num autômato de pilha equivalente (Sipser, Lema 2.21) e simula uma cadeia nele.
- **AP → GLC**: converte um autômato de pilha numa gramática equivalente (Sipser, Lema 2.27).
- **Simulador de AP**: simula o autômato (não-determinístico) com busca em largura sobre as configurações, mostrando o caminho até a aceitação, a pilha a cada passo e a transição usada.
- **Gerador de cadeias**: gera cadeias de uma GLC de forma aleatória ou sistemática (busca em largura nas derivações mais à esquerda), mostrando a derivação de cada uma.

Back-end em Python (FastAPI) e front-end web (React + TypeScript), no mesmo formato do Projeto 1.

## Arquivos
- `glc.py`        – leitura e representação da gramática
- `ap.py`         – autômato de pilha (JSON) e simulador
- `conversoes.py` – GLC → AP e AP → GLC
- `gerador.py`    – geração aleatória e sistemática de cadeias
- `visual.py`     – código Graphviz (.dot) do autômato
- `main.py`       – linha de comando
- `testes.py`     – testes (inclui verificação de equivalência em todas as cadeias até tamanho 6)
- `api.py`        – API FastAPI (contrato em `CONTRATO.md`)
- `exemplos/`     – autômatos de exemplo em JSON e gramáticas de exemplo
- `front-glc/`    – front-end Vite + React + TypeScript

## Formatos

Gramática: uma regra por linha, `->` (ou `→`) e `|`, não-terminais em maiúscula, `ε`, `λ`, `epsilon` ou `&` para vazio.
Alternativa vazia entre `|` é erro (escreva ε); não-terminal sem regra também é erro.

    S -> a S b | &

Autômato de pilha: JSON com estados, alfabetos, estado inicial, finais e transições
(`le`, `desempilha`, `empilha`; `""` é ε). Exemplos em `exemplos/`.

## Linha de comando
    python main.py glc2ap "S -> a S b | &" aabb
    python main.py ap2glc exemplos/an_bn.json
    python main.py gerar "S -> a S b | &" 10
    python -m unittest testes -v

## Aplicação web

Pré-requisitos: Python 3.9+, Node 18+ e Graphviz (`dot` no PATH; no Windows: `winget install Graphviz.Graphviz`).

**1. API** (terminal 1, na raiz do projeto):

    pip install -r requirements.txt
    uvicorn api:app --reload --port 8000

Teste rápido: http://localhost:8000/docs

**2. Front-end** (terminal 2):

    cd front-glc
    npm install        # só na primeira vez
    npm run dev

Abra http://localhost:5173 e escolha a aba. Nas abas com simulação, a animação avança um passo por
segundo (com botões de pausar e de passo a passo): o estado atual acende no desenho, a pilha aparece
com o topo em cima e o resultado final fica verde (aceita) ou vermelho (rejeita).

## Versão do Davi Malheiros

Um colega do grupo, Davi Malheiros, fez um gerador aleatório de cadeias com GLC que roda direto no
navegador, sem servidor (um único HTML). A versão original fica intacta em `versao-malheiros/index.html`.
As ideias de interface dele (tema claro com cabeçalho em gradiente, cards, derivação numerada com
não-terminais destacados, cards de conceitos, mensagens de erro claras) foram trazidas para o front principal.
