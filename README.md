# Agente de Triagem de Chamados de Suporte N1

Projeto prático em Python: agentes de IA para triagem de chamados de suporte
técnico — classificação, diagnóstico, base de conhecimento (RAG) e
priorização por SLA.

## Estado atual (v5)

- **Agente classificador** por regras de palavras-chave: categoria
  (rede, hardware, acesso, software), urgência e impacto, com justificativa
  de cada decisão.
- **SLA simples**: matriz urgência x impacto -> prioridade P1–P4 e prazo de
  primeira resposta.
- **Agente de diagnóstico**: ping, DNS e espaço em disco de verdade, escolhidos pela categoria do chamado.
- **Classificador com LLM (Gemini)**: `python -m src.main --llm` classifica via API gratuita; sem chave ou com falha, cai para as regras. Chave no arquivo `.env` (ver `.env.example`).
- **Base de conhecimento (RAG)**: 12 procedimentos de suporte N1 em `data/base_conhecimento.json`; busca por relevância (TF-IDF) sugere o procedimento certo junto da triagem.
- **Agente de resposta**: escreve a primeira resposta ao usuário usando o procedimento da base como contexto interno; com `--llm` o Gemini escreve, sem chave/rede um modelo offline assume. Nunca expõe passos internos nem pede senha.
- 10 chamados de exemplo com gabarito esperado e testes automatizados.

## Como rodar

```bash
python -m src.main                 # triagem por regras
python -m src.main --llm           # triagem com LLM (chave no .env)
python tests/test_classificador.py # confere contra o gabarito
python tests/test_diagnostico.py   # testes do diagnóstico
python tests/test_base.py          # base de conhecimento: 10/10
python tests/test_llm.py           # sem chave/timeout cai para as regras
python tests/test_resposta.py      # resposta sugerida: 10/10
```

O pacote já vem com o `.env` pronto (`GEMINI_API_KEY=`); é só colar a chave.
Sem dependências externas (só biblioteca padrão do Python).

## Próximos passos

- Tela em Streamlit + relatório final do chamado
- Diagnóstico avançado: IP/gateway, CPU/memória
- Orquestração com LangGraph (agentes em grafo)
- RAG com embeddings/ChromaDB (hoje a busca é TF-IDF)
