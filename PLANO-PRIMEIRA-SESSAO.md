# Agente de Triagem de Suporte N1 — primeira sessão

Objetivo de hoje à noite (30–45 min): sair do zero com a estrutura criada e o primeiro agente classificando chamados de exemplo. Sem depender de chave de API no primeiro dia.

## Estrutura que vamos criar juntos

```text
agente-triagem-suporte/
├── README.md
├── requirements.txt
├── .env.example
├── data/
│   └── chamados_exemplo.json
├── src/
│   ├── __init__.py
│   ├── modelos.py        # chamado, categoria, urgência, impacto
│   ├── classificador.py  # agente 1: categoria + urgência + impacto
│   ├── sla.py            # agente 4 (versão simples): prioridade e prazo
│   └── main.py           # roda a triagem nos exemplos
└── tests/
    └── test_classificador.py
```

## Ordem da sessão

1. **Ambiente (5 min)** — criar o ambiente virtual e o `requirements.txt` vazio por enquanto; o MVP roda só com a biblioteca padrão do Python.
2. **Modelos (10 min)** — `modelos.py` com as categorias (rede, hardware, acesso, software), urgência e impacto.
3. **Classificador v1 (15 min)** — regras por palavras-chave primeiro (ex.: "sem internet", "não liga", "senha", "travando"). Funciona offline e você entende cada decisão; o LLM entra depois como evolução, não como muleta.
4. **SLA simples (10 min)** — matriz urgência × impacto → prioridade (P1–P4) e prazo de resposta.
5. **Teste com 5 chamados reais de exemplo** — incluindo um de rede com prazo ("preciso entregar um relatório até às 15h"), um de acesso e um de hardware.

## Critério de "pronto hoje"

Rodar `python -m src.main` e ver, para cada chamado de exemplo: categoria, urgência, impacto, prioridade e prazo de SLA — sem erro.

## Próximas sessões (não hoje)

- Ferramentas de diagnóstico reais: ping, DNS, disco, IP/gateway
- Trocar/complementar as regras por LLM (Groq ou Gemini, camada gratuita) com LangGraph
- RAG com ChromaDB e ~20 soluções escritas por você
- Tela em Streamlit + relatório final do chamado
- README de portfólio no GitHub com demonstração

## Decisão pra quando chegarmos no LLM

Groq (rápido, camada gratuita generosa) ou Gemini (integra fácil com conta Google). Não precisa decidir hoje — a v1 não usa nenhum dos dois.
