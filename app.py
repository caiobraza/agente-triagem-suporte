# -*- coding: utf-8 -*-
"""Tela do Agente de Triagem de Chamados de Suporte N1 (Streamlit).

Uso (na raiz do projeto):
    pip install streamlit
    streamlit run app.py

Abre no navegador: cole um chamado (ou escolha um de exemplo) e veja a
triagem completa — categoria, urgência, impacto, prioridade, SLA,
diagnóstico, procedimento da base de conhecimento e resposta sugerida.
"""
import os

import streamlit as st

# No Streamlit Community Cloud (celular/navegador), a chave vem dos
# "Secrets" do app; localmente continua vindo do .env. Nunca grave a
# chave no código nem no repositório.
try:
    _chave = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    _chave = ""
if _chave and not os.environ.get("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = _chave

from src.grafo import USANDO_LANGGRAPH, executar
from src.main import carregar_chamados
from src.modelos import Chamado

st.set_page_config(
    page_title="Triagem de Suporte N1", page_icon="🛠️", layout="wide"
)

# --- Visual futurista: fundo escuro, neon ciano/violeta, vidro fosco. ---
st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(900px 500px at 15% -10%, rgba(0,229,255,.14), transparent 60%),
            radial-gradient(800px 500px at 90% 0%, rgba(139,92,246,.16), transparent 60%),
            #0a0e17;
    }
    h1 {
        background: linear-gradient(90deg, #00e5ff, #8b5cf6, #00e5ff);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent !important;
        letter-spacing: .5px;
    }
    [data-testid="stMetric"] {
        background: rgba(17, 24, 39, .72);
        border: 1px solid rgba(0, 229, 255, .35);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 0 18px rgba(0, 229, 255, .12);
        backdrop-filter: blur(6px);
    }
    [data-testid="stMetricLabel"] { color: #7dd3fc !important; }
    [data-testid="stMetricValue"] { color: #e5f6ff !important; }
    .stButton > button {
        background: linear-gradient(90deg, #0891b2, #7c3aed);
        color: #ffffff;
        border: 1px solid rgba(0, 229, 255, .6);
        border-radius: 12px;
        padding: .65rem 1.6rem;
        font-weight: 700;
        box-shadow: 0 0 22px rgba(0, 229, 255, .35);
        transition: transform .15s ease, box-shadow .15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 0 32px rgba(139, 92, 246, .55);
        color: #ffffff;
    }
    [data-testid="stSidebar"] {
        background: rgba(10, 14, 23, .92);
        border-right: 1px solid rgba(0, 229, 255, .25);
    }
    .cartao {
        background: rgba(17, 24, 39, .72);
        border: 1px solid rgba(139, 92, 246, .4);
        border-radius: 14px;
        padding: 16px 20px;
        margin: 10px 0;
        box-shadow: 0 0 18px rgba(139, 92, 246, .12);
    }
    .cartao h3 { color: #a5f3fc; margin-top: 0; }
    /* Celular: cartões de métrica empilham e o botão ocupa a largura. */
    @media (max-width: 640px) {
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
        [data-testid="stHorizontalBlock"] > div {
            flex: 1 1 42% !important; min-width: 42% !important;
        }
        .stButton > button { width: 100%; padding: .9rem 1rem; }
        h1 { font-size: 1.55rem !important; }
        .cartao { padding: 12px 14px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛠️ Agente de Triagem de Suporte N1")
st.caption(
    "Classificação, diagnóstico, base de conhecimento (RAG), SLA e "
    "resposta sugerida — com Gemini quando há chave no `.env`, e regras "
    "offline como reserva."
)

usar_llm = st.sidebar.toggle("Usar LLM (Gemini)", value=True)
st.sidebar.caption(
    "Sem chave ou com a API fora do ar, a triagem cai para as regras "
    "automaticamente — nada quebra."
)
motor = "LangGraph" if USANDO_LANGGRAPH else "executor simples"
st.sidebar.caption(f"Fluxo dos agentes: classificar → diagnosticar → base → responder ({motor}).")

exemplos = carregar_chamados()
opcoes = ["— escrever um chamado novo —"] + [
    f"#{c.id} [{c.setor}] {c.titulo}" for c in exemplos
]
escolha = st.selectbox("Chamado de exemplo", opcoes)

if escolha == opcoes[0]:
    setor = st.text_input("Setor", placeholder="Ex.: Financeiro")
    titulo = st.text_input("Título", placeholder="Ex.: Internet caiu no setor todo")
    descricao = st.text_area(
        "Descrição", placeholder="Descreva o problema como o usuário contaria..."
    )
    chamado = Chamado(id=0, titulo=titulo, descricao=descricao, setor=setor or "—")
else:
    chamado = exemplos[opcoes.index(escolha) - 1]
    st.info(f"**Setor:** {chamado.setor}\n\n**{chamado.titulo}**\n\n{chamado.descricao}")

if st.button("⚡ Triar chamado", type="primary"):
    if not chamado.titulo.strip() and not chamado.descricao.strip():
        st.warning("Escreva pelo menos o título ou a descrição do chamado.")
        st.stop()

    with st.spinner("Triando..."):
        estado = executar(chamado, usar_llm=usar_llm)
        t = estado["triagem"]
        testes = estado["testes"]
        artigo = estado["artigo"]
        resposta, origem = estado["resposta"], estado["origem_resposta"]

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Categoria", t.categoria.value)
    col2.metric("Urgência", t.urgencia.value)
    col3.metric("Impacto", t.impacto.value)
    col4.metric("Prioridade", t.prioridade)
    col5.metric("Prazo de resposta", f"{t.prazo_resposta_horas:g}h")

    st.markdown(f"**Justificativa:** {t.justificativa}")

    if testes:
        linhas = "<br>".join(
            f"{'✅' if teste['ok'] else '❌'} <b>{teste['teste']}</b>: {teste['detalhe']}"
            for teste in testes
        )
        st.markdown(
            f'<div class="cartao"><h3>🔎 Diagnóstico</h3>{linhas}</div>',
            unsafe_allow_html=True,
        )

    if artigo:
        st.markdown(
            f'<div class="cartao"><h3>📚 Base de conhecimento</h3>'
            f"<b>[{artigo['id']}] {artigo['titulo']}</b><br>{artigo['procedimento']}</div>",
            unsafe_allow_html=True,
        )

    st.subheader(f"💬 Resposta sugerida ao usuário ({origem})")
    st.success(resposta)
