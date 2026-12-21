# -*- coding: utf-8 -*-
"""Agente 1 — Classificador v1 (regras por palavras-chave).

Funciona offline e cada decisão é explicável: a justificativa diz quais
sinais foram encontrados no texto. O LLM entra depois como evolução,
comparando acertos contra este gabarito.
"""
from src.modelos import Categoria, Chamado, Impacto, Urgencia

# Sinais por categoria. A ordem importa: categorias mais específicas
# (acesso, rede) são testadas antes das genéricas (software).
SINAIS_CATEGORIA = [
    (Categoria.ACESSO, [
        "senha", "acesso negado", "permissão", "permissao", "login",
        "não consigo entrar", "nao consigo entrar", "conta bloqueada",
        "pasta compartilhada",
    ]),
    (Categoria.REDE, [
        "internet", "vpn", "wi-fi", "wifi", "rede", "sem conexão",
        "sem conexao", "não conecta", "nao conecta",
    ]),
    (Categoria.HARDWARE, [
        "não liga", "nao liga", "impressora", "monitor", "teclado",
        "mouse", "tela", "bateria", "cabo", "tomada",
    ]),
    (Categoria.SOFTWARE, [
        "outlook", "excel", "sistema", "travando", "lento", "fecha sozinho",
        "erro ao abrir", "atualização", "atualizacao",
    ]),
]

# Sinais de urgência: o usuário está parado ou tem prazo?
SINAIS_URGENCIA_ALTA = [
    "ninguém consegue", "ninguem consegue", "não consigo trabalhar",
    "nao consigo trabalhar", "não consigo entrar", "nao consigo entrar",
    "parou", "fora do ar", "não liga", "nao liga", "sem ela não",
    "sem ela nao", "até às", "ate as", "agora",
]
SINAIS_URGENCIA_BAIXA = [
    "não é urgente", "nao e urgente", "quando puderem", "dá para trabalhar",
    "da para trabalhar", "de vez em quando",
]

# Sinais de impacto: quantas pessoas/áreas são afetadas?
SINAIS_IMPACTO_ALTO = [
    "ninguém", "ninguem", "todos", "inteira", "inteiro", "setor inteiro",
    "loja inteira", "empresa toda",
]
SINAIS_IMPACTO_MEDIO = [
    "do rh", "do financeiro", "do comercial", "precisamos",
]


def _contem(texto: str, sinais: list[str]) -> list[str]:
    return [s for s in sinais if s in texto]


def classificar_categoria(chamado: Chamado) -> tuple[Categoria, str]:
    for categoria, sinais in SINAIS_CATEGORIA:
        encontrados = _contem(chamado.texto, sinais)
        if encontrados:
            return categoria, f"sinais de {categoria.value}: {', '.join(encontrados)}"
    return Categoria.SOFTWARE, "nenhum sinal conhecido; categoria padrão software"


def classificar_urgencia(chamado: Chamado) -> tuple[Urgencia, str]:
    alta = _contem(chamado.texto, SINAIS_URGENCIA_ALTA)
    if alta:
        return Urgencia.ALTA, f"usuário parado/prazo: {', '.join(alta)}"
    baixa = _contem(chamado.texto, SINAIS_URGENCIA_BAIXA)
    if baixa:
        return Urgencia.BAIXA, f"consegue trabalhar: {', '.join(baixa)}"
    return Urgencia.MEDIA, "sem sinal forte de urgência"


def classificar_impacto(chamado: Chamado) -> tuple[Impacto, str]:
    alto = _contem(chamado.texto, SINAIS_IMPACTO_ALTO)
    if alto:
        return Impacto.ALTO, f"afeta muita gente: {', '.join(alto)}"
    medio = _contem(chamado.texto, SINAIS_IMPACTO_MEDIO)
    if medio:
        return Impacto.MEDIO, f"afeta equipe/setor: {', '.join(medio)}"
    return Impacto.BAIXO, "afeta só o solicitante"
