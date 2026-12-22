# Agente de Triagem de Chamados de Suporte N1

Projeto prático em Python: agentes de IA para triagem de chamados de suporte
técnico — classificação, diagnóstico, base de conhecimento (RAG) e
priorização por SLA.

## Estado atual (v7)

- **Agente classificador** por regras de palavras-chave: categoria
  (rede, hardware, acesso, software), urgência e impacto, com justificativa
  de cada decisão.
- **SLA simples**: matriz urgência x impacto -> prioridade P1–P4 e prazo de
  primeira resposta.
- **Agente de diagnóstico**: ping, DNS e espaço em disco de verdade, escolhidos pela categoria do chamado.
- **Classificador com LLM (Gemini)**: `python -m src.main --llm` classifica via API gratuita; sem chave ou com falha, cai para as regras. Chave no arquivo `.env` (ver `.env.example`).
- **Base de conhecimento (RAG)**: 12 procedimentos de suporte N1 em `data/base_conhecimento.json`; busca por relevância (TF-IDF) sugere o procedimento certo junto da triagem.
- **Agente de resposta**: escreve a primeira resposta ao usuário usando o procedimento da base como contexto interno; com `--llm` o Gemini escreve, sem chave/rede um modelo offline assume. Nunca expõe passos internos nem pede senha.
- **Orquestração com LangGraph** (`src/grafo.py`): cada agente é um nó do
  grafo — classificar → diagnosticar → buscar na base → responder — e o
  estado viaja de nó em nó. Sem o LangGraph instalado, um executor
  simples roda os mesmos nós na mesma ordem.
- **Tela web (Streamlit)**: `app.py` mostra a triagem completa no navegador
  — chamado novo ou de exemplo, métricas de categoria/prioridade/SLA,
  diagnóstico, procedimento da base e resposta sugerida.
- 10 chamados de exemplo com gabarito esperado e testes automatizados.

## Como rodar

```bash
pip install streamlit langgraph    # tela web + orquestração em grafo
streamlit run app.py               # abre a tela no navegador
python -m src.main                 # triagem por regras
python -m src.main --llm           # triagem com LLM (chave no .env)
python tests/test_classificador.py # confere contra o gabarito
python tests/test_diagnostico.py   # testes do diagnóstico
python tests/test_base.py          # base de conhecimento: 10/10
python tests/test_llm.py           # sem chave/timeout cai para as regras
python tests/test_resposta.py      # resposta sugerida: 10/10
python tests/test_grafo.py         # os 10 chamados atravessam o grafo
```

O pacote já vem com o `.env` pronto (`GEMINI_API_KEY=`); é só colar a chave.
Sem dependências externas (só biblioteca padrão do Python).

## Próximos passos

- Relatório final do chamado (exportar a triagem)
- Diagnóstico avançado: IP/gateway, CPU/memória
- RAG com embeddings/ChromaDB (hoje a busca é TF-IDF)


## Rodar no celular (Streamlit Community Cloud, grátis)

O app publicado roda no servidor e abre no navegador do celular —
não precisa instalar Python no aparelho.

1. Acesse https://share.streamlit.io e entre com a conta do GitHub.
2. **Create app** → repositório `caiobraza/agente-triagem-suporte`,
   branch `main`, arquivo principal `app.py`.
3. Em **Advanced settings → Secrets**, cole (com a sua chave real):

   ```toml
   GEMINI_API_KEY = "sua-chave-aqui"
   ```

   Sem a chave, o app funciona igual com as regras offline.
4. **Deploy**. Ao terminar, abra o link gerado no celular e use
   "Adicionar à tela inicial" para virar um atalho como app.

Observação: no servidor, os diagnósticos de ping/DNS/disco testam o
ambiente do servidor, não o seu aparelho — a triagem, a base de
conhecimento, o SLA e a resposta sugerida funcionam normalmente.
