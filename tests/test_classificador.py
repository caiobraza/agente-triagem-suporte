# -*- coding: utf-8 -*-
"""Testes do classificador contra o gabarito esperado.

Uso (na raiz do projeto):  python -m pytest tests/ -v
Sem pytest instalado, rode:  python tests/test_classificador.py
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.main import carregar_chamados, triar  # noqa: E402


def test_triagem_contra_gabarito():
    gabarito = {
        item["id"]: item
        for item in json.loads((RAIZ / "data" / "gabarito_esperado.json").read_text(encoding="utf-8"))
    }
    for chamado in carregar_chamados():
        esperado = gabarito[chamado.id]
        resultado = triar(chamado)
        assert resultado.categoria.value == esperado["categoria"], (
            f"chamado {chamado.id}: categoria {resultado.categoria.value} != {esperado['categoria']}"
        )
        assert resultado.urgencia.value == esperado["urgencia"], (
            f"chamado {chamado.id}: urgência {resultado.urgencia.value} != {esperado['urgencia']}"
        )
        assert resultado.impacto.value == esperado["impacto"], (
            f"chamado {chamado.id}: impacto {resultado.impacto.value} != {esperado['impacto']}"
        )


if __name__ == "__main__":
    test_triagem_contra_gabarito()
    print("OK: 10/10 chamados classificados conforme o gabarito.")
