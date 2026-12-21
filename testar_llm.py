# -*- coding: utf-8 -*-
"""Diagnóstico da chamada ao Gemini: mostra o erro real, sem esconder.

Uso (na raiz do projeto):  python testar_llm.py
A chave nunca é impressa.
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from src.classificador_llm import URL, _ler_chave  # noqa: E402

chave = _ler_chave()
if not chave:
    print("ERRO: chave não encontrada. Confira o arquivo .env na raiz")
    print("com uma linha: GEMINI_API_KEY=sua-chave")
    raise SystemExit(1)

print(f"Chave encontrada ({len(chave)} caracteres). Chamando a API...")

corpo = json.dumps(
    {"contents": [{"parts": [{"text": "Responda apenas: ok"}]}]}
).encode("utf-8")
requisicao = urllib.request.Request(
    URL,
    data=corpo,
    headers={"Content-Type": "application/json", "x-goog-api-key": chave},
    method="POST",
)
try:
    with urllib.request.urlopen(requisicao, timeout=60) as resposta:
        dados = json.loads(resposta.read().decode("utf-8"))
    texto = dados["candidates"][0]["content"]["parts"][0]["text"]
    print(f"SUCESSO: a API respondeu '{texto.strip()}'")
except urllib.error.HTTPError as erro:
    detalhe = erro.read().decode("utf-8", errors="replace")
    print(f"ERRO HTTP {erro.code}: {detalhe[:500]}")
except Exception as erro:  # noqa: BLE001 - diagnóstico quer o erro cru
    print(f"ERRO: {type(erro).__name__}: {erro}")
