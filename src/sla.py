# -*- coding: utf-8 -*-
"""Agente 4 (versão simples) — Prioridade e prazo de SLA.

Matriz urgência x impacto (prática ITIL) -> prioridade P1..P4 e prazo
de primeira resposta em horas úteis.
"""
from src.modelos import Impacto, Urgencia

# (urgência, impacto) -> (prioridade, prazo de resposta em horas)
MATRIZ = {
    (Urgencia.ALTA, Impacto.ALTO): ("P1", 1),
    (Urgencia.ALTA, Impacto.MEDIO): ("P1", 1),
    (Urgencia.ALTA, Impacto.BAIXO): ("P2", 4),
    (Urgencia.MEDIA, Impacto.ALTO): ("P2", 4),
    (Urgencia.MEDIA, Impacto.MEDIO): ("P3", 8),
    (Urgencia.MEDIA, Impacto.BAIXO): ("P3", 8),
    (Urgencia.BAIXA, Impacto.ALTO): ("P3", 8),
    (Urgencia.BAIXA, Impacto.MEDIO): ("P4", 24),
    (Urgencia.BAIXA, Impacto.BAIXO): ("P4", 24),
}


def definir_prioridade(urgencia: Urgencia, impacto: Impacto) -> tuple[str, float]:
    return MATRIZ[(urgencia, impacto)]
