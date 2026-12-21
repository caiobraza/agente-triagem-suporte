# -*- coding: utf-8 -*-
"""Agente classificador com LLM (Gemini, camada gratuita).

Entra quando o chamado foge das palavras-chave do classificador por
regras. Sem chave de API ou com qualquer falha, retorna None e quem
chama usa o classificador por regras — o sistema nunca para por
causa do LLM.

A chave fica no arquivo .env na raiz do projeto (nunca no código):
    GEMINI_API_KEY=sua-chave-aqui
"""
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from src.modelos import Categoria, Chamado, Impacto, Urgencia

RAIZ = Path(__file__).resolve().parent.parent
MODELO = "gemini-3.8-flash"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"

PROMPT = """Você é um analista de suporte N1 fazendo triagem de chamados.
Classifique o chamado abaixo e responda SOMENTE com um JSON válido,
sem texto antes ou depois, neste formato exato:
{{"categoria": "rede|hardware|acesso|software", "urgencia": "baixa|media|alta", "impacto": "baixo|medio|alto", "justificativa": "uma frase curta"}}

Critérios:
- categoria: rede (internet, VPN, Wi-Fi), hardware (equipamento físico),
  acesso (senha, permissão, login), software (sistema, aplicativo).
- urgencia: alta se o usuário está parado ou tem prazo; baixa se consegue
  trabalhar; media nos demais casos.
- impacto: alto se afeta muita gente/setor inteiro; medio se afeta uma
  equipe; baixo se afeta só o solicitante.

Chamado:
Setor: {setor}
Título: {titulo}
Descrição: {descricao}"""


def _ler_chave() -> str | None:
    """Lê GEMINI_API_KEY do ambiente ou do arquivo .env da raiz."""
    chave = os.environ.get("GEMINI_API_KEY")
    if chave:
        return chave
    env = RAIZ / ".env"
    if env.exists():
        for linha in env.read_text(encoding="utf-8").splitlines():
            if linha.strip().startswith("GEMINI_API_KEY="):
                return linha.split("=", 1)[1].strip().strip('"').strip("'") or None
    return None


def classificar_com_llm(chamado: Chamado) -> tuple[Categoria, Urgencia, Impacto, str] | None:
    """Classifica com o Gemini. Retorna None se não der (sem chave/falha)."""
    chave = _ler_chave()
    if not chave:
        return None

    corpo = json.dumps(
        {
            "contents": [
                {
                    "parts": [
                        {
                            "text": PROMPT.format(
                                setor=chamado.setor,
                                titulo=chamado.titulo,
                                descricao=chamado.descricao,
                            )
                        }
                    ]
                }
            ],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
        }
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
    except urllib.error.HTTPError as erro:
        if erro.code == 429:  # camada gratuita: limite de chamadas
            import time

            time.sleep(15)
            try:
                with urllib.request.urlopen(requisicao, timeout=60) as resposta:
                    dados = json.loads(resposta.read().decode("utf-8"))
            except Exception:
                return None
        else:
            return None
    except Exception:
        # Timeout, rede, SSL: qualquer falha cai para as regras.
        return None
    try:
        texto = dados["candidates"][0]["content"]["parts"][0]["text"]
        resultado = json.loads(texto)
        return (
            Categoria(resultado["categoria"]),
            Urgencia(resultado["urgencia"]),
            Impacto(resultado["impacto"]),
            f"LLM (Gemini): {resultado.get('justificativa', 'sem justificativa')}",
        )
    except (urllib.error.URLError, KeyError, IndexError, ValueError, TimeoutError):
        return None
