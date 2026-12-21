# -*- coding: utf-8 -*-
"""Agente de conhecimento — busca na base de procedimentos (RAG v1).

Recuperação por relevância textual (TF-IDF simples, só biblioteca
padrão): compara o chamado com cada artigo da base e devolve os mais
parecidos. É a metade "retrieval" do RAG; a geração da resposta com
LLM entra depois, usando estes artigos como contexto.

Evolução planejada: embeddings (Gemini) + ChromaDB para busca por
significado, não só por palavras.
"""
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

from src.modelos import Chamado

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_BASE = RAIZ / "data" / "base_conhecimento.json"

PALAVRAS_VAZIAS = {
    "a", "o", "e", "de", "do", "da", "dos", "das", "em", "no", "na",
    "nos", "nas", "um", "uma", "para", "pra", "com", "sem", "que",
    "não", "nao", "se", "ao", "à", "os", "as", "meu", "minha", "ele",
    "ela", "isso", "está", "esta", "foi", "ser", "ter", "já", "ja",
}


def _normalizar(texto: str) -> list[str]:
    """Minúsculas, sem acento, só palavras úteis."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    palavras = re.findall(r"[a-z0-9]+", texto)
    return [p for p in palavras if p not in PALAVRAS_VAZIAS and len(p) > 2]


def carregar_base() -> list[dict]:
    return json.loads(ARQUIVO_BASE.read_text(encoding="utf-8"))


def buscar(chamado: Chamado, limite: int = 2) -> list[dict]:
    """Artigos mais relevantes para o chamado, com pontuação.

    Retorna lista de {"artigo": dict, "pontuacao": float}, ordenada
    da maior para a menor relevância. Lista vazia se nada casar.
    """
    base = carregar_base()
    consulta = Counter(_normalizar(f"{chamado.titulo} {chamado.descricao}"))
    if not consulta:
        return []

    # IDF: palavra que aparece em muitos artigos vale menos.
    documentos = [
        Counter(_normalizar(f"{a['titulo']} {a['sintomas']}")) for a in base
    ]
    total = len(base)
    idf = {}
    for doc in documentos:
        for palavra in doc:
            idf[palavra] = idf.get(palavra, 0) + 1
    idf = {p: math.log((total + 1) / (n + 1)) + 1 for p, n in idf.items()}

    resultados = []
    for artigo, doc in zip(base, documentos):
        pontos = sum(
            consulta[p] * doc[p] * idf.get(p, 1.0)
            for p in consulta
            if p in doc
        )
        if pontos > 0:
            resultados.append({"artigo": artigo, "pontuacao": round(pontos, 2)})

    resultados.sort(key=lambda r: r["pontuacao"], reverse=True)
    return resultados[:limite]
