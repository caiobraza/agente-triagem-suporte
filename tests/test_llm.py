# -*- coding: utf-8 -*-
"""Testes do classificador com LLM (sem chamar a API de verdade).

O que importa: sem chave, retorna None e a triagem cai para as regras
sem quebrar. A chamada real à API é testada rodando o main com --llm.

Uso (na raiz do projeto):  python tests/test_llm.py
"""
import os
import sys
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.classificador_llm import classificar_com_llm  # noqa: E402
from src.main import triar  # noqa: E402
from src.modelos import Chamado  # noqa: E402

CHAMADO = Chamado(
    id=99,
    titulo="Não consigo emitir nota",
    descricao="O botão de emitir gira e volta pra mesma tela, sem erro nenhum.",
    setor="Financeiro",
)


def test_sem_chave_retorna_none():
    with patch.dict(os.environ, {}, clear=True), patch(
        "src.classificador_llm.RAIZ", Path("/pasta-que-nao-existe")
    ):
        assert classificar_com_llm(CHAMADO) is None


def test_triagem_com_llm_sem_chave_cai_para_regras():
    with patch.dict(os.environ, {}, clear=True), patch(
        "src.classificador_llm.RAIZ", Path("/pasta-que-nao-existe")
    ):
        resultado = triar(CHAMADO, usar_llm=True)
    assert resultado.categoria is not None
    assert resultado.prioridade in ("P1", "P2", "P3", "P4")


def test_timeout_da_api_retorna_none():
    # Regressão 2026-12-20: TimeoutError escapava e derrubava a triagem.
    with patch.dict(os.environ, {"GEMINI_API_KEY": "chave-de-teste"}, clear=True), patch(
        "src.classificador_llm.urllib.request.urlopen",
        side_effect=TimeoutError("The read operation timed out"),
    ):
        assert classificar_com_llm(CHAMADO) is None


if __name__ == "__main__":
    test_sem_chave_retorna_none()
    test_triagem_com_llm_sem_chave_cai_para_regras()
    test_timeout_da_api_retorna_none()
    print("OK: LLM sem chave ou com timeout cai para as regras sem quebrar.")
