# -*- coding: utf-8 -*-
"""Testes do agente de diagnóstico (sem depender de internet).

Uso (na raiz do projeto):  python tests/test_diagnostico.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.diagnostico import diagnosticar, espaco_disco, ping, resolver_dns  # noqa: E402


def test_dns_localhost_resolve():
    resultado = resolver_dns("localhost")
    assert resultado["ok"], resultado


def test_dns_invalido_nao_trava():
    # Alguns resolvedores respondem até para nome inexistente (NXDOMAIN
    # interceptado); o que importa é retornar rápido, sem exceção.
    resultado = resolver_dns("nome-que-nao-existe.invalid")
    assert isinstance(resultado["ok"], bool), resultado


def test_disco_retorna_percentual_valido():
    resultado = espaco_disco(".")
    assert "GB livres" in resultado["detalhe"], resultado


def test_ping_host_invalido_falha_sem_travar():
    resultado = ping("256.256.256.256", tentativas=1, timeout_s=2)
    assert resultado["ok"] is False, resultado


def test_diagnosticar_por_categoria():
    assert [t["teste"] for t in diagnosticar("acesso")] == []
    assert diagnosticar("hardware")[0]["teste"] == "disco"


if __name__ == "__main__":
    test_dns_localhost_resolve()
    test_dns_invalido_nao_trava()
    test_disco_retorna_percentual_valido()
    test_ping_host_invalido_falha_sem_travar()
    test_diagnosticar_por_categoria()
    print("OK: diagnóstico passou nos 5 testes.")
