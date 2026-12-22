# -*- coding: utf-8 -*-
"""Testes do grafo: os 10 chamados de exemplo atravessam os 4 nós
(classificar -> diagnosticar -> buscar_base -> responder) e saem com
triagem, artigo da base e resposta preenchidos — com ou sem LangGraph.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.grafo import USANDO_LANGGRAPH, executar
from src.main import carregar_chamados


def main() -> None:
    chamados = carregar_chamados()
    for chamado in chamados:
        estado = executar(chamado, usar_llm=False)
        assert estado["triagem"].prioridade in {"P1", "P2", "P3", "P4"}, chamado.id
        assert isinstance(estado["testes"], list), chamado.id
        assert estado["artigo"] is not None, chamado.id
        assert estado["resposta"].strip(), chamado.id
    motor = "LangGraph" if USANDO_LANGGRAPH else "executor simples (sem LangGraph)"
    print(f"OK: {len(chamados)}/{len(chamados)} chamados atravessaram o grafo ({motor}).")


if __name__ == "__main__":
    main()
