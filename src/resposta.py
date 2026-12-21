# -*- coding: utf-8 -*-
"""Agente de resposta — escreve a primeira resposta ao usuário.

Usa o procedimento da base de conhecimento como contexto interno.
Com --llm e chave no .env, o Gemini escreve a resposta; sem chave,
sem internet ou com qualquer falha, um modelo offline (template)
assume — igual ao classificador, o sistema nunca para por causa
do LLM.

Regra de segurança: o procedimento é interno. A resposta ao usuário
nunca expõe passos internos (Active Directory, escalonamento,
servidor) e nunca pede senha.
"""
import json
import urllib.request

from src.classificador_llm import URL, _ler_chave
from src.modelos import Triagem

# Primeira pergunta/verificação segura por categoria (offline).
PRIMEIRO_PASSO = {
    "rede": (
        "Para adiantar: o problema afeta só o seu computador ou colegas "
        "do setor também? Se puder, me diga o horário em que começou."
    ),
    "hardware": (
        "Para adiantar: o equipamento apresenta alguma luz, barulho ou "
        "mensagem na tela? Se houver número de patrimônio, pode me passar."
    ),
    "acesso": (
        "Para adiantar: me confirme seu nome completo e matrícula. "
        "Nunca envie sua senha por aqui."
    ),
    "software": (
        "Para adiantar: aparece alguma mensagem de erro? Se sim, me "
        "passe o texto dela e o horário em que aconteceu."
    ),
}

PROMPT = """Você é um analista de suporte N1 escrevendo a PRIMEIRA resposta
ao usuário que abriu o chamado abaixo. Escreva em português, tom cordial
e direto, no máximo 5 linhas curtas, sem markdown.

A resposta deve:
- confirmar que o chamado foi recebido e está em atendimento;
- informar a prioridade {prioridade} e o prazo de primeira resposta de
  {prazo}h;
- fazer UMA pergunta ou verificação simples e segura que ajude o
  diagnóstico, inspirada no procedimento interno;
- assinar apenas "Equipe de Suporte N1".

Nunca exponha passos internos do procedimento (ferramentas internas,
escalonamento, servidores), nunca peça senha e não prometa prazo menor
que o informado.

Chamado:
Setor: {setor}
Título: {titulo}
Descrição: {descricao}
Categoria: {categoria}

Procedimento interno (contexto, não copie para o usuário):
{procedimento}"""


def _prazo_texto(horas: float) -> str:
    return f"{horas:g}"


def resposta_template(triagem: Triagem) -> str:
    """Primeira resposta offline, sem LLM."""
    passo = PRIMEIRO_PASSO[triagem.categoria.value]
    return (
        f"Olá! Recebemos seu chamado \"{triagem.chamado.titulo}\" e ele "
        f"já está em atendimento, com prioridade {triagem.prioridade} "
        f"e prazo de primeira resposta de "
        f"{_prazo_texto(triagem.prazo_resposta_horas)}h. {passo} "
        f"Obrigado por avisar. — Equipe de Suporte N1"
    )


def _resposta_llm(triagem: Triagem, artigo: dict | None) -> str | None:
    chave = _ler_chave()
    if not chave:
        return None
    procedimento = artigo["procedimento"] if artigo else "sem procedimento na base"
    corpo = json.dumps(
        {
            "contents": [
                {
                    "parts": [
                        {
                            "text": PROMPT.format(
                                prioridade=triagem.prioridade,
                                prazo=_prazo_texto(triagem.prazo_resposta_horas),
                                setor=triagem.chamado.setor,
                                titulo=triagem.chamado.titulo,
                                descricao=triagem.chamado.descricao,
                                categoria=triagem.categoria.value,
                                procedimento=procedimento,
                            )
                        }
                    ]
                }
            ],
            "generationConfig": {"temperature": 0.3},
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
        texto = dados["candidates"][0]["content"]["parts"][0]["text"].strip()
        return texto or None
    except Exception:
        # Sem rede, cota estourada, timeout: o template assume.
        return None


def gerar_resposta(
    triagem: Triagem, artigo: dict | None = None, usar_llm: bool = False
) -> tuple[str, str]:
    """Retorna (texto da resposta, origem: 'LLM (Gemini)' ou 'modelo offline')."""
    if usar_llm:
        texto = _resposta_llm(triagem, artigo)
        if texto:
            return texto, "LLM (Gemini)"
    return resposta_template(triagem), "modelo offline"
