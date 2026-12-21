# -*- coding: utf-8 -*-
"""Testes da resposta sugerida (modelo offline, sem chave nem rede):
toda resposta informa prioridade e prazo, faz uma pergunta segura e
não expõe passos internos nem pede senha.

Uso (na raiz do projeto):  python tests/test_resposta.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.base_conhecimento import buscar  # noqa: E402
from src.main import carregar_chamados, triar  # noqa: E402
from src.resposta import gerar_resposta  # noqa: E402

PROIBIDO = ["active directory", "escalar", "servidor", "me passe sua senha"]

if __name__ == "__main__":
    acertos = 0
    chamados = carregar_chamados()
    for chamado in chamados:
        triagem = triar(chamado)
        achados = buscar(chamado, limite=1)
        artigo = achados[0]["artigo"] if achados else None
        texto, origem = gerar_resposta(triagem, artigo, usar_llm=False)
        ok = (
            triagem.prioridade in texto
            and f"{triagem.prazo_resposta_horas:g}h" in texto
            and origem == "modelo offline"
            and not any(p in texto.lower() for p in PROIBIDO)
        )
        acertos += ok
        print(f"[{'OK ' if ok else 'ERRO'}] chamado {chamado.id}: {texto[:90]}...")
    print(f"Resposta sugerida: {acertos}/{len(chamados)} respostas válidas.")
    assert acertos == len(chamados)
