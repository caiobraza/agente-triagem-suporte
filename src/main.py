# -*- coding: utf-8 -*-
"""Roda a triagem nos chamados de exemplo.

Uso (na raiz do projeto):  python -m src.main
"""
import json
from pathlib import Path

from src.classificador import (
    classificar_categoria,
    classificar_impacto,
    classificar_urgencia,
)
from src.base_conhecimento import buscar
from src.classificador_llm import classificar_com_llm
from src.diagnostico import diagnosticar
from src.modelos import Chamado, Triagem
from src.resposta import gerar_resposta
from src.sla import definir_prioridade

RAIZ = Path(__file__).resolve().parent.parent


def triar(chamado: Chamado, usar_llm: bool = False) -> Triagem:
    if usar_llm:
        resultado = classificar_com_llm(chamado)
        if resultado is not None:
            categoria, urgencia, impacto, justificativa = resultado
            prioridade, prazo = definir_prioridade(urgencia, impacto)
            return Triagem(
                chamado=chamado,
                categoria=categoria,
                urgencia=urgencia,
                impacto=impacto,
                prioridade=prioridade,
                prazo_resposta_horas=prazo,
                justificativa=justificativa,
            )
        # Sem chave ou API falhou: cai para as regras, sem parar.
    categoria, just_cat = classificar_categoria(chamado)
    urgencia, just_urg = classificar_urgencia(chamado)
    impacto, just_imp = classificar_impacto(chamado)
    prioridade, prazo = definir_prioridade(urgencia, impacto)
    return Triagem(
        chamado=chamado,
        categoria=categoria,
        urgencia=urgencia,
        impacto=impacto,
        prioridade=prioridade,
        prazo_resposta_horas=prazo,
        justificativa=f"{just_cat}; {just_urg}; {just_imp}",
    )


def carregar_chamados() -> list[Chamado]:
    dados = json.loads((RAIZ / "data" / "chamados_exemplo.json").read_text(encoding="utf-8"))
    return [Chamado(**item) for item in dados]


def main() -> None:
    import sys

    usar_llm = "--llm" in sys.argv
    for chamado in carregar_chamados():
        t = triar(chamado, usar_llm=usar_llm)
        print(f"#{t.chamado.id} [{t.chamado.setor}] {t.chamado.titulo}")
        print(
            f"   categoria={t.categoria.value}  urgência={t.urgencia.value}  "
            f"impacto={t.impacto.value}  prioridade={t.prioridade}  "
            f"prazo_resposta={t.prazo_resposta_horas}h"
        )
        print(f"   justificativa: {t.justificativa}")
        for teste in diagnosticar(t.categoria.value):
            marca = "OK " if teste["ok"] else "FALHA"
            print(f"   diagnóstico [{marca}] {teste['teste']}: {teste['detalhe']}")
        achados = buscar(chamado, limite=1)
        artigo = achados[0]["artigo"] if achados else None
        if artigo:
            print(f"   base [{artigo['id']}] {artigo['titulo']}")
            print(f"   procedimento: {artigo['procedimento']}")
        resposta, origem = gerar_resposta(t, artigo, usar_llm=usar_llm)
        print(f"   resposta sugerida [{origem}]: {resposta}")


if __name__ == "__main__":
    main()
