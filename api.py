"""API FastAPI do Projeto 2 (veja CONTRATO.md). Rodar: uvicorn api:app --port 8000"""
import shutil
import subprocess
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ap import AP, ErroAP, simular
from conversoes import ap_para_glc, glc_para_ap
from gerador import gerar_aleatorio_contando, gerar_sistematico
from glc import ErroGramatica, ler_gramatica
from visual import para_dot

app = FastAPI(title="LFC - Projeto 2")
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_methods=["*"],
    allow_headers=["*"],
)


class GlcParaApIn(BaseModel):
    gramatica: str = Field(max_length=3000)
    cadeia: str = Field(default="", max_length=200)


class ApParaGlcIn(BaseModel):
    ap: dict[str, Any]


class SimularIn(BaseModel):
    ap: dict[str, Any]
    cadeia: str = Field(default="", max_length=200)


class GerarIn(BaseModel):
    gramatica: str = Field(max_length=3000)
    modo: Literal["aleatorio", "sistematico"] = "sistematico"
    quantidade: int = Field(default=10, ge=1, le=200)
    max_tamanho: int = Field(default=8, ge=0, le=30)


@app.exception_handler(ErroGramatica)
@app.exception_handler(ErroAP)
async def _erro_entrada(_: Request, erro: Exception):
    return JSONResponse(status_code=400, content={"detail": str(erro)})


@app.exception_handler(RequestValidationError)
async def _erro_validacao(_: Request, erro: RequestValidationError):
    partes = []
    for e in erro.errors():
        campo = ".".join(str(x) for x in e["loc"] if x != "body")
        partes.append(f"{campo}: {e['msg']}")
    return JSONResponse(status_code=400,
                        content={"detail": "Entrada inválida (" + "; ".join(partes) + ")."})


def para_svg(ap):
    """Converte o AP em SVG chamando o executável `dot` do Graphviz."""
    if shutil.which("dot") is None:
        raise HTTPException(
            500, "Graphviz não encontrado: instale o Graphviz e coloque o "
                 "executável 'dot' no PATH.")
    try:
        r = subprocess.run(["dot", "-Tsvg"], input=para_dot(ap).encode("utf-8"),
                           capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        raise HTTPException(500, "O Graphviz demorou demais para desenhar o autômato.")
    if r.returncode != 0:
        raise HTTPException(500, "Erro do Graphviz: " + r.stderr.decode("utf-8", "replace"))
    svg = r.stdout.decode("utf-8")
    return svg[svg.find("<svg"):]


@app.get("/health")
def saude():
    return {"status": "ok"}


@app.post("/glc-para-ap")
def rota_glc_para_ap(corpo: GlcParaApIn):
    g = ler_gramatica(corpo.gramatica)
    ap = glc_para_ap(g)
    return {"ap": ap.para_json(), "svg": para_svg(ap),
            "simulacao": simular(ap, corpo.cadeia)}


@app.post("/ap-para-glc")
def rota_ap_para_glc(corpo: ApParaGlcIn):
    g = ap_para_glc(AP.de_json(corpo.ap))
    return {"gramatica": g.para_texto(), "num_regras": g.num_regras(),
            "variavel_inicial": g.inicial}


@app.post("/simular")
def rota_simular(corpo: SimularIn):
    ap = AP.de_json(corpo.ap)
    return {"svg": para_svg(ap), "simulacao": simular(ap, corpo.cadeia)}


@app.post("/gerar")
def rota_gerar(corpo: GerarIn):
    g = ler_gramatica(corpo.gramatica)
    interrompidas = 0
    if corpo.modo == "aleatorio":
        cadeias, derivacoes, interrompidas = gerar_aleatorio_contando(
            g, corpo.quantidade, corpo.max_tamanho)
    else:
        cadeias, derivacoes = gerar_sistematico(g, corpo.quantidade, corpo.max_tamanho)
    return {"cadeias": cadeias, "derivacoes": derivacoes, "interrompidas": interrompidas}
