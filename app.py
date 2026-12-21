# -*- coding: utf-8 -*-
"""Tela do Agente de Triagem de Chamados de Suporte N1 (Streamlit).

Uso (na raiz do projeto):
    pip install streamlit
    streamlit run app.py

Abre no navegador: cole um chamado (ou escolha um de exemplo) e veja a
triagem completa — categoria, urgência, impacto, prioridade, SLA,
diagnóstico, procedimento da base de conhecimento e resposta sugerida.
"""
import streamlit as st

from src.base_conhecimento import buscar
from src.diagnostico import diagnosticar
from src.main import carregar_chamados, triar
from src.modelos import Chamado
from src.resposta import gerar_resposta

st.set_page_config(page_title="Triagem de Suporte N1", page_icon="🛠️")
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

if st.button("Triar chamado", type="primary"):
    if not chamado.titulo.strip() and not chamado.descricao.strip():
        st.warning("Escreva pelo menos o título ou a descrição do chamado.")
        st.stop()

    with st.spinner("Triando..."):
        t = triar(chamado, usar_llm=usar_llm)
        achados = buscar(chamado, limite=1)
        artigo = achados[0]["artigo"] if achados else None
        testes = diagnosticar(t.categoria.value)
        resposta, origem = gerar_resposta(t, artigo, usar_llm=usar_llm)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Categoria", t.categoria.value)
    col2.metric("Urgência", t.urgencia.value)
    col3.metric("Impacto", t.impacto.value)
    col4.metric("Prioridade", t.prioridade)
    col5.metric("Prazo de resposta", f"{t.prazo_resposta_horas:g}h")

    st.markdown(f"**Justificativa:** {t.justificativa}")

    if testes:
        st.subheader("Diagnóstico")
        for teste in testes:
            marca = "✅" if teste["ok"] else "❌"
            st.write(f"{marca} **{teste['teste']}**: {teste['detalhe']}")

    if artigo:
        st.subheader("Base de conhecimento")
        st.markdown(f"**[{artigo['id']}] {artigo['titulo']}**")
        st.write(artigo["procedimento"])

    st.subheader(f"Resposta sugerida ao usuário ({origem})")
    st.success(resposta)
