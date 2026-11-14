import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# Configuração da Página
# ---------------------------------------------------------
st.set_page_config(
    page_title="UFPI - Análise do Funil de E-Commerce",
    page_icon="📊",
    layout="wide"
)

# Estilo personalizado (Cores corporativas: Navy Blue & Steel Blue)
st.markdown("""
    <style>
    .main { background-color: #F8FAFC; }
    .stMetric { background-color: #FFFFFF; padding: 15px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    h1, h2, h3 { color: #1B365D; }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Carregamento de Dados
# ---------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv('dados-loja-online.csv')
    df['data_hora'] = pd.to_datetime(df['data_hora'])
    df['mes_nome'] = df['data_hora'].dt.strftime('%b/%Y')
    return df

df = load_data()

# ---------------------------------------------------------
# Cabeçalho
# ---------------------------------------------------------
st.title("📊 Relatório Interativo do Funil de E-Commerce (2026)")
st.caption("Universidade Federal do Piauí - UFPI | Tecnologia em Gestão de Dados | Discentes: Hélder Estevão Dias & Aluísio Alves Lima")
st.markdown("---")

# ---------------------------------------------------------
# Filtros na Barra Lateral
# ---------------------------------------------------------
st.sidebar.header("🔍 Filtros Globais")

canais = st.sidebar.multiselect("Canal de Aquisição", options=df['canal'].unique(), default=df['canal'].unique())
dispositivos = st.sidebar.multiselect("Dispositivo", options=df['dispositivo'].unique(), default=df['dispositivo'].unique())
regioes = st.sidebar.multiselect("Região Geográfica", options=df['regiao'].unique(), default=df['regiao'].unique())

# Filtragem do DataFrame
df_filtered = df[
    (df['canal'].isin(canais)) &
    (df['dispositivo'].isin(dispositivos)) &
    (df['regiao'].isin(regioes))
]

# ---------------------------------------------------------
# Cartões de KPI
# ---------------------------------------------------------
total_sessoes = len(df_filtered)
total_conversoes = df_filtered['converteu'].sum()
taxa_conversao = (total_conversoes / total_sessoes * 100) if total_sessoes > 0 else 0
receita_total = df_filtered['valor_pedido'].sum()
ticket_medio = (receita_total / total_conversoes) if total_conversoes > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Receita Total", f"R$ {receita_total:,.2f}")
col2.metric("Total de Sessões", f"{total_sessoes:,}")
col3.metric("Taxa de Conversão", f"{taxa_conversao:.2f}%")
col4.metric("Ticket Médio", f"R$ {ticket_medio:,.2f}")

st.markdown("---")

# ---------------------------------------------------------
# Gráficos Principais (Linha 1)
# ---------------------------------------------------------
col_g1, col_g2 = st.columns(2)

with col_g1:
    st.subheader("📈 Evolução Temporal Mensal da Receita")
    # Correção do Pandas 2.2+: 'ME' em vez de 'M'
    df_temp = df_filtered.set_index('data_hora').resample('ME')['valor_pedido'].sum().reset_index()
    fig_temp = px.line(
        df_temp, x='data_hora', y='valor_pedido',
        labels={'data_hora': 'Mês', 'valor_pedido': 'Receita (R$)'},
        color_discrete_sequence=['#1B365D'],
        markers=True
    )
    fig_temp.update_layout(template="plotly_white")
    st.plotly_chart(fig_temp, use_container_width=True)

with col_g2:
    st.subheader("🎯 Desempenho do Funil por Canal")
    df_canal = df_filtered.groupby('canal').agg({'converteu': 'mean', 'valor_pedido': 'sum'}).reset_index()
    df_canal['converteu_pct'] = df_canal['converteu'] * 100
    fig_canal = px.bar(
        df_canal, x='canal', y='converteu_pct',
        text_auto='.2f',
        labels={'canal': 'Canal', 'converteu_pct': 'Taxa de Conversão (%)'},
        color_discrete_sequence=['#2C5282']
    )
    fig_canal.update_layout(template="plotly_white")
    st.plotly_chart(fig_canal, use_container_width=True)

# ---------------------------------------------------------
# Diagnóstico Técnico (Linha 2)
# ---------------------------------------------------------
col_g3, col_g4 = st.columns(2)

with col_g3:
    st.subheader("⚡ Paradoxo de Simpson (Landing A vs B)")
    df_ab = df_filtered.groupby(['dispositivo', 'versao_landing'])['converteu'].mean().reset_index()
    df_ab['converteu_pct'] = df_ab['converteu'] * 100
    fig_ab = px.bar(
        df_ab, x='dispositivo', y='converteu_pct', color='versao_landing',
        barmode='group',
        labels={'dispositivo': 'Dispositivo', 'converteu_pct': 'Conversão (%)', 'versao_landing': 'Landing Page'},
        color_discrete_map={'A': '#1B365D', 'B': '#0EA5E9'}
    )
    fig_ab.update_layout(template="plotly_white")
    st.plotly_chart(fig_ab, use_container_width=True)

with col_g4:
    st.subheader("⏳ Decaimento por Latência do Servidor")
    bins = [0, 300, 400, 500, 650, 800, 3000]
    labels = ['120-300ms', '301-400ms', '401-500ms', '501-650ms', '651-800ms', '>800ms']
    df_filtered['faixa_latencia'] = pd.cut(df_filtered['latencia_ms'], bins=bins, labels=labels)
    df_lat = df_filtered.groupby('faixa_latencia', observed=False)['converteu'].mean().reset_index()
    df_lat['converteu_pct'] = df_lat['converteu'] * 100
    fig_lat = px.line(
        df_lat, x='faixa_latencia', y='converteu_pct',
        labels={'faixa_latencia': 'Faixa de Latência', 'converteu_pct': 'Conversão (%)'},
        color_discrete_sequence=['#E53E3E'],
        markers=True
    )
    fig_lat.update_layout(template="plotly_white")
    st.plotly_chart(fig_lat, use_container_width=True)