import streamlit as st
import plotly.express as px
from metrics import (
    load_data,
    receita_total,
    total_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento,
    receita_por_mes,
)
from agent import perguntar_ao_agente

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")

df = load_data()

# Menu lateral
st.sidebar.title("📊 Data Pilot")
pagina = st.sidebar.radio("Navegação", ["Painel", "Converse com os dados"])

if pagina == "Painel":
    st.title("Painel de Vendas")
    st.caption("Visão consolidada das vendas por categoria e período (pedidos concluídos).")

    categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())
    categoria_selecionada = st.sidebar.selectbox("Filtrar por categoria", categorias)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Receita total", f"R$ {receita_total(df, categoria_selecionada):,.2f}")
    col2.metric("Pedidos concluídos", total_pedidos(df, categoria_selecionada))
    col3.metric("Ticket médio", f"R$ {ticket_medio(df, categoria_selecionada):,.2f}")
    col4.metric("Clientes únicos", clientes_unicos(df, categoria_selecionada))
    col5.metric("Taxa de cancelamento", f"{taxa_cancelamento(df, categoria_selecionada)}%")

    st.subheader("Receita por mês")
    mensal = receita_por_mes(df, categoria_selecionada)
    fig = px.line(
        mensal,
        x="mes",
        y="receita",
        markers=True,
        labels={"mes": "Mês", "receita": "Receita (R$)"},
    )
    st.plotly_chart(fig, use_container_width=True)

else:
    st.title("Converse com os dados")
    st.caption("Faça perguntas em linguagem natural. O Python calcula os dados e a IA explica.")

    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    for m in st.session_state.mensagens:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    pergunta = st.chat_input("Ex: Qual foi a receita total e a taxa de cancelamento?")
    if pergunta:
        st.session_state.mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Consultando dados e gerando resposta..."):
                resposta = perguntar_ao_agente(pergunta)
                st.markdown(resposta)

        st.session_state.mensagens.append({"role": "assistant", "content": resposta})