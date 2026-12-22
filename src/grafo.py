# -*- coding: utf-8 -*-
"""Orquestração dos agentes em grafo (LangGraph).

Cada agente vira um nó do grafo, e o estado (um dicionário) viaja de nó
em nó acumulando resultados:

    classificar ──> diagnosticar ──> buscar_base ──> responder

- classificar: categoria/urgência/impacto/prioridade/SLA (Gemini ou regras)
- diagnosticar: ping/DNS/disco de verdade, conforme a categoria
- buscar_base: procedimento da base de conhecimento (RAG)
- responder: primeira resposta ao usuário (Gemini ou modelo offline)

Sem o LangGraph instalado, um executor simples roda os mesmos nós na
mesma ordem — o projeto nunca para por falta de dependência, igual ao
LLM. Com `pip install langgraph`, o grafo de verdade assume.
"""
from typing import Optional, TypedDict

from src.base_conhecimento import buscar
from src.diagnostico import diagnosticar
from src.main import triar
from src.modelos import Chamado, Triagem
from src.resposta import gerar_resposta


class Estado(TypedDict, total=False):
    chamado: Chamado
    usar_llm: bool
    triagem: Triagem
    testes: list
    artigo: Optional[dict]
    resposta: str
    origem_resposta: str


def no_classificar(estado: Estado) -> dict:
    t = triar(estado["chamado"], usar_llm=estado.get("usar_llm", False))
    return {"triagem": t}


def no_diagnosticar(estado: Estado) -> dict:
    return {"testes": diagnosticar(estado["triagem"].categoria.value)}


def no_buscar_base(estado: Estado) -> dict:
    achados = buscar(estado["chamado"], limite=1)
    return {"artigo": achados[0]["artigo"] if achados else None}


def no_responder(estado: Estado) -> dict:
    resposta, origem = gerar_resposta(
        estado["triagem"], estado.get("artigo"),
        usar_llm=estado.get("usar_llm", False),
    )
    return {"resposta": resposta, "origem_resposta": origem}


NOS = [
    ("classificar", no_classificar),
    ("diagnosticar", no_diagnosticar),
    ("buscar_base", no_buscar_base),
    ("responder", no_responder),
]


def _montar_grafo_langgraph():
    """Monta o StateGraph do LangGraph; None se a biblioteca não existir."""
    try:
        from langgraph.graph import END, StateGraph
    except ImportError:
        return None
    grafo = StateGraph(Estado)
    for nome, funcao in NOS:
        grafo.add_node(nome, funcao)
    grafo.set_entry_point(NOS[0][0])
    for (atual, _), (proximo, _) in zip(NOS, NOS[1:]):
        grafo.add_edge(atual, proximo)
    grafo.add_edge(NOS[-1][0], END)
    return grafo.compile()


_GRAFO = _montar_grafo_langgraph()
USANDO_LANGGRAPH = _GRAFO is not None


def executar(chamado: Chamado, usar_llm: bool = False) -> Estado:
    """Roda o fluxo completo e devolve o estado final com tudo dentro."""
    inicial: Estado = {"chamado": chamado, "usar_llm": usar_llm}
    if _GRAFO is not None:
        return _GRAFO.invoke(inicial)
    estado = dict(inicial)
    for _, funcao in NOS:
        estado.update(funcao(estado))
    return estado
