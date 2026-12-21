# -*- coding: utf-8 -*-
"""Modelos do Agente de Triagem de Suporte N1.

Um chamado entra como texto livre (título + descrição + setor) e sai
classificado: categoria, urgência, impacto, prioridade e prazo de SLA.
"""
from dataclasses import dataclass
from enum import Enum


class Categoria(Enum):
    REDE = "rede"
    HARDWARE = "hardware"
    ACESSO = "acesso"
    SOFTWARE = "software"


class Urgencia(Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"


class Impacto(Enum):
    BAIXO = "baixo"
    MEDIO = "medio"
    ALTO = "alto"


@dataclass
class Chamado:
    id: int
    titulo: str
    descricao: str
    setor: str

    @property
    def texto(self) -> str:
        """Título + descrição em minúsculas, para busca por palavras-chave."""
        return f"{self.titulo} {self.descricao}".lower()


@dataclass
class Triagem:
    chamado: Chamado
    categoria: Categoria
    urgencia: Urgencia
    impacto: Impacto
    prioridade: str          # P1 (crítica) a P4 (baixa)
    prazo_resposta_horas: float
    justificativa: str       # por que o agente decidiu assim (transparência)
