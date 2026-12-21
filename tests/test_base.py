# -*- coding: utf-8 -*-
"""Testes da base de conhecimento: cada chamado de exemplo tem que
recuperar o artigo certo como o mais relevante.

Uso (na raiz do projeto):  python tests/test_base.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.base_conhecimento import buscar  # noqa: E402
from src.main import carregar_chamados  # noqa: E402

# Chamado de exemplo -> artigo esperado no topo da busca.
ESPERADO = {
    1: "kb-001",   # sem internet no setor
    2: "kb-002",   # senha
    3: "kb-003",   # não liga
    4: "kb-004",   # outlook
    5: "kb-005",   # impressora
    6: "kb-006",   # vpn
    7: "kb-007",   # monitor
    8: "kb-008",   # sistema fora do ar
    9: "kb-009",   # pasta compartilhada
    10: "kb-010",  # excel lento
}


if __name__ == "__main__":
    acertos = 0
    for chamado in carregar_chamados():
        achados = buscar(chamado, limite=1)
        topo = achados[0]["artigo"]["id"] if achados else "nenhum"
        esperado = ESPERADO[chamado.id]
        marca = "OK " if topo == esperado else "ERRO"
        if topo == esperado:
            acertos += 1
        print(f"[{marca}] chamado {chamado.id}: topo={topo} esperado={esperado}")
    print(f"Base de conhecimento: {acertos}/{len(ESPERADO)} artigos certos no topo.")
    assert acertos == len(ESPERADO)
