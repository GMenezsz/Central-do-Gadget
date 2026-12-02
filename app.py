# Bibliotecas: manipulação de dados, gráficos e dashboard
import base64
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image

# ---------- CONFIGURAÇÃO DA PÁGINA ----------
# Pasta com as imagens (fica ao lado do app.py)
PASTA_ASSETS = Path(__file__).parent / "assets"

# Ícone da aba do navegador: assets/controle.png (se não existir, usa o emoji)
ARQUIVO_ICONE = PASTA_ASSETS / "controle.png"
icone_pagina = Image.open(ARQUIVO_ICONE) if ARQUIVO_ICONE.exists() else "📱"

st.set_page_config(page_title="Central do Gadget", page_icon=icone_pagina, layout="wide")

# ---------- TEMA ----------
# O padrão é o tema claro (definido no .streamlit/config.toml).

VERDE = "#15803D"
VERDE_CARD = "#1E7F83"  # cor dos cards e do subtítulo "Controle de vendas"
PETROLEO = "#0F766E"
COR_SUBTITULO = VERDE_CARD  # mesma cor dos cards
PALETA = [VERDE, PETROLEO, "#65A30D", "#0891B2", "#CA8A04", "#7C3AED", "#DB2777", "#EA580C"]
ALTURA_GRAFICO = 360  # mesma altura para todos os gráficos

CSS = """
<style>
.block-container, [data-testid="stMainBlockContainer"] { max-width: 1500px; padding-left: 2rem; padding-right: 2rem; }
.titulo-app { font-size: 2.6rem; font-weight: 800; line-height: 1.1; margin: 0; }
.subtitulo-app { font-size: 1.2rem; font-weight: 600; color: __COR_SUB__; margin: 0 0 1rem 0; }
.card-verde { position: relative; background: __VERDE__; color: #FFFFFF; border-radius: 14px; padding: 18px 22px;
              box-shadow: 0 2px 8px rgba(0,0,0,.15); min-height: 130px; margin-bottom: 14px; }
.card-titulo { font-size: .95rem; font-weight: 600; opacity: .95; padding-right: 50px; }
.card-seta { position: absolute; top: 14px; right: 16px; width: 32px; height: 32px; border-radius: 50%;
             background: rgba(255,255,255,.25); display: flex; align-items: center; justify-content: center;
             font-size: 1rem; font-weight: 800; }
.card-valor { font-size: 2rem; font-weight: 800; line-height: 1.2; margin: 4px 0; overflow-wrap: anywhere; }
.card-detalhe { font-size: .85rem; opacity: .9; }
div[data-testid="stMetric"] { border: 1px solid rgba(128,128,128,.35); border-radius: 12px; padding: 14px 18px; }
</style>
"""
st.markdown(CSS.replace("__COR_SUB__", COR_SUBTITULO).replace("__VERDE__", VERDE_CARD), unsafe_allow_html=True)

# ---------- TÍTULO ----------
st.markdown(
    '<div class="titulo-app">Central do Gadget</div><div class="subtitulo-app">Controle de vendas</div>',
    unsafe_allow_html=True,
)

# Caminho do arquivo bruto (funciona de qualquer pasta onde o terminal esteja)
ARQUIVO_BRUTO = Path(__file__).parent / "planilhas" / "desafio_lojas_vendas.csv"


# ---------- FUNÇÕES AUXILIARES ----------
def real(valor):
    # Formato brasileiro: R$ 17.404,00
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def icone_aba(nome, emoji):
    # Transforma o PNG da pasta assets em texto (base64) para aparecer no nome da aba.
    # Se a imagem não existir, usa o emoji no lugar.
    caminho = PASTA_ASSETS / nome
    if not caminho.exists():
        return emoji
    imagem = Image.open(caminho).convert("RGBA")
    imagem.thumbnail((64, 64))  # reduz a imagem para não pesar a página
    buffer = BytesIO()
    imagem.save(buffer, format="PNG")
    return "![](data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode() + ")"


def card_verde(titulo, valor, detalhe):
    st.markdown(
        f'<div class="card-verde"><div class="card-seta">▲</div><div class="card-titulo">{titulo}</div>'
        f'<div class="card-valor">{valor}</div><div class="card-detalhe">{detalhe}</div></div>',
        unsafe_allow_html=True,
    )


def padronizar_grafico(fig, titulo):
    # Mesmo tamanho, margens, título e balão (hover) em todos os gráficos
    fig.update_layout(
        title=dict(text=f"<b>{titulo}</b>", x=0, font=dict(size=16)),
        height=ALTURA_GRAFICO,
        margin=dict(l=10, r=10, t=60, b=10),
        separators=",.",  # decimal com vírgula e milhar com ponto
        xaxis_title=None,
        yaxis_title=None,
        legend_title=None,
        hoverlabel=dict(bgcolor="white", bordercolor=VERDE, font=dict(color="#1F2937", size=13)),
    )
    return fig


# ---------- EXTRACT + TRANSFORM (código do tratamento_dados.py e do main.py) ----------
# O cache evita refazer o tratamento a cada clique no dashboard
@st.cache_data
def carregar_dados():
    bruto = pd.read_csv(ARQUIVO_BRUTO, sep="\x00", header=None, encoding="utf-8")

    df = bruto[0].str.split(";", expand=True)
    df.columns = df.iloc[0].str.strip()
    df.columns.name = None
    df = df.iloc[1:].reset_index(drop=True)

    df = df.drop_duplicates(keep="first").reset_index(drop=True)
    df = df.replace(r"^\s*$", np.nan, regex=True)

    padronizar_data = pd.to_datetime(df["data_venda"], format="mixed", dayfirst=True, errors="coerce")
    df["data_venda"] = padronizar_data.dt.strftime("%d/%m/%Y")
    df["data"] = padronizar_data  # coluna de data de verdade, usada nos filtros e gráficos

    padronizar_preco = (
        df["preco_unitario"].astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace("\u00a0", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
    )
    df["preco_unitario"] = pd.to_numeric(padronizar_preco, errors="coerce").fillna(0)

    df["venda_id"] = df["venda_id"].str.strip().str.upper()
    df["loja"] = df["loja"].str.split().str.join(" ").str.strip().str.title()
    df["produto"] = df["produto"].str.strip().str.title().fillna("Não informado")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)

    # Aqui o arquivo bruto ainda é texto (no main.py ele já vinha numérico do CSV tratado)
    df["desconto_reais"] = pd.to_numeric(
        df["desconto_reais"].astype(str).str.replace(",", ".", regex=False).str.strip(),
        errors="coerce",
    ).fillna(0)

    # Colunas calculadas (uma por venda)
    df["total venda"] = (df["preco_unitario"] * df["quantidade"]) - df["desconto_reais"]
    df["faturamento bruto"] = df["preco_unitario"] * df["quantidade"]

    return df


df = carregar_dados()

# ---------- FILTROS (barra lateral) ----------
st.sidebar.header("Filtros")

lojas = st.sidebar.multiselect(
    "Loja", sorted(df["loja"].dropna().unique()), default=sorted(df["loja"].dropna().unique())
)
produtos = st.sidebar.multiselect(
    "Produto", sorted(df["produto"].dropna().unique()), default=sorted(df["produto"].dropna().unique())
)

datas_validas = df["data"].dropna()
periodo = st.sidebar.date_input(
    "Período",
    value=(datas_validas.min().date(), datas_validas.max().date()),
    min_value=datas_validas.min().date(),
    max_value=datas_validas.max().date(),
)

# Aplica os filtros no df (vendas sem data válida são mantidas)
df = df[df["loja"].isin(lojas) & df["produto"].isin(produtos)]
if len(periodo) == 2:
    df = df[df["data"].between(pd.Timestamp(periodo[0]), pd.Timestamp(periodo[1])) | df["data"].isna()]

if df.empty:
    st.warning("Nenhuma venda encontrada com esses filtros.")
    st.stop()

# ---------- ANÁLISES (código do main.py, agora sobre o df filtrado) ----------
loja_mais_vendas = (
    df[["loja", "total venda"]]
    .groupby("loja", as_index=False)
    .sum()
    .sort_values(by="total venda", ascending=False)
    .reset_index(drop=True)
)

faturamento_bruto = (
    df[["loja", "faturamento bruto"]]
    .groupby("loja", as_index=False)
    .sum()
    .sort_values(by="faturamento bruto", ascending=False)
    .reset_index(drop=True)
)

mais_vendido_loja = (
    df.groupby(["loja", "produto"], as_index=False)[["quantidade", "total venda"]]
    .sum()
    .sort_values(by=["quantidade"], ascending=False)
    .groupby("loja", as_index=False)
    .first()
    .sort_values(by="quantidade", ascending=False)
    .reset_index(drop=True)
)

produto_nao_informado = int((df["produto"] == "Não informado").sum())

# Ranking de produtos por quantidade (sem o "Não informado")
ranking_produtos = (
    df[df["produto"] != "Não informado"]
    .groupby("produto", as_index=False)["quantidade"]
    .sum()
    .sort_values("quantidade", ascending=False)
    .reset_index(drop=True)
)
if ranking_produtos.empty:
    nome_top, qtd_top = "—", 0
else:
    nome_top, qtd_top = ranking_produtos.loc[0, "produto"], ranking_produtos.loc[0, "quantidade"]

# ---------- INDICADORES ----------
st.markdown("### **Indicadores**")

# Linha 1: cards verdes
c1, c2, c3 = st.columns(3)
with c1:
    card_verde("Total vendido", real(df["total venda"].sum()), "Já com os descontos")
with c2:
    card_verde("Faturamento bruto", real(df["faturamento bruto"].sum()), "Antes dos descontos")
with c3:
    card_verde("Produto que mais vende", nome_top, f"{qtd_top:,.0f}".replace(",", ".") + " unidades vendidas")

# Linha 2: demais indicadores alinhados em linha
d1, d2, d3 = st.columns(3)
d1.metric("Descontos", real(df["desconto_reais"].sum()))
d2.metric("Nº de vendas", f"{len(df):,}".replace(",", "."))
d3.metric("Produtos não informados", produto_nao_informado)

st.divider()

# ---------- FORMATAÇÃO EM R$ (apenas para apresentação e para o Excel) ----------
df_formatado = df.drop(columns="data").copy()
colunas = ["preco_unitario", "desconto_reais", "faturamento bruto", "total venda"]

for col in colunas:
    df_formatado[col] = df_formatado[col].map(real)

loja_mais_vendas_f = loja_mais_vendas.copy()
faturamento_bruto_f = faturamento_bruto.copy()
mais_vendido_loja_f = mais_vendido_loja.copy()

loja_mais_vendas_f["total venda"] = loja_mais_vendas_f["total venda"].map(real)
faturamento_bruto_f["faturamento bruto"] = faturamento_bruto_f["faturamento bruto"].map(real)
mais_vendido_loja_f["total venda"] = mais_vendido_loja_f["total venda"].map(real)

# ---------- ABAS ----------
aba1, aba2, aba3 = st.tabs([
    f"{icone_aba('analise.png', '📈')} Visão geral",
    f"{icone_aba('loja.png', '🏬')} Lojas e produtos",
    f"{icone_aba('pasta.png', '🗂️')} Dados",
])

# ----- Aba 1: visão geral -----
with aba1:
    esquerda, direita = st.columns(2)

    with esquerda:
        # Total vendido x faturamento bruto por loja (barras lado a lado)
        comparativo = (
            loja_mais_vendas.merge(faturamento_bruto, on="loja")
            .rename(columns={"total venda": "Total venda", "faturamento bruto": "Faturamento bruto"})
            .melt(id_vars="loja", var_name="tipo", value_name="valor")
        )
        fig = px.bar(
            comparativo, x="loja", y="valor", color="tipo", barmode="group",
            color_discrete_sequence=[VERDE, PETROLEO],
        )
        fig.update_traces(
            hovertemplate="<b>%{fullData.name}</b><br>Loja: %{x}<br>R$ %{y:,.2f}<extra></extra>"
        )
        padronizar_grafico(fig, "Total vendido x faturamento bruto por loja")
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1))
        st.plotly_chart(fig)

    with direita:
        # Evolução mensal do total vendido
        vendas_mes = (
            df.dropna(subset=["data"])
            .assign(mes=lambda d: d["data"].dt.to_period("M").dt.to_timestamp())
            .groupby("mes", as_index=False)["total venda"]
            .sum()
        )
        fig = px.line(vendas_mes, x="mes", y="total venda", markers=True, color_discrete_sequence=[VERDE])
        fig.update_traces(
            hovertemplate="<b>Total venda</b><br>Mês: %{x|%m/%Y}<br>R$ %{y:,.2f}<extra></extra>"
        )
        padronizar_grafico(fig, "Evolução mensal do total vendido")
        fig.update_layout(xaxis_tickformat="%m/%Y")
        st.plotly_chart(fig)

# ----- Aba 2: lojas e produtos -----
with aba2:
    esquerda, direita = st.columns(2)

    with esquerda:
        fig = px.bar(loja_mais_vendas, x="loja", y="total venda", color_discrete_sequence=[VERDE])
        fig.update_traces(
            texttemplate="R$ %{y:,.0f}", textposition="outside", cliponaxis=False,
            hovertemplate="<b>Total venda</b><br>Loja: %{x}<br>R$ %{y:,.2f}<extra></extra>",
        )
        padronizar_grafico(fig, "Total vendido por loja")
        st.plotly_chart(fig)

    with direita:
        fig = px.bar(faturamento_bruto, x="loja", y="faturamento bruto", color_discrete_sequence=[PETROLEO])
        fig.update_traces(
            texttemplate="R$ %{y:,.0f}", textposition="outside", cliponaxis=False,
            hovertemplate="<b>Faturamento bruto</b><br>Loja: %{x}<br>R$ %{y:,.2f}<extra></extra>",
        )
        padronizar_grafico(fig, "Faturamento bruto por loja")
        st.plotly_chart(fig)

    esquerda, direita = st.columns(2)

    with esquerda:
        # Produto mais vendido em cada loja
        fig = px.bar(
            mais_vendido_loja, x="loja", y="quantidade", color="produto", text="produto",
            color_discrete_sequence=PALETA,
        )
        fig.update_traces(
            textposition="inside",
            hovertemplate="<b>Produto mais vendido</b><br>Loja: %{x}<br>Produto: %{fullData.name}<br>%{y:,.0f} un.<extra></extra>",
        )
        padronizar_grafico(fig, "Produto mais vendido por loja")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig)

    with direita:
        # Top 10 produtos mais vendidos no geral
        fig = px.bar(
            ranking_produtos.head(10), x="quantidade", y="produto", orientation="h",
            color_discrete_sequence=[PETROLEO],
        )
        fig.update_traces(
            hovertemplate="<b>Quantidade vendida</b><br>Produto: %{y}<br>%{x:,.0f} un.<extra></extra>"
        )
        padronizar_grafico(fig, "Top 10 produtos (quantidade)")
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig)

    st.markdown("**Produto mais vendido por loja**")
    st.dataframe(mais_vendido_loja_f, hide_index=True)

# ----- Aba 3: dados completos -----
with aba3:
    st.dataframe(df_formatado, hide_index=True)

    # ---------- LOAD: Excel com uma aba para cada tabela (igual ao main.py, respeitando os filtros) ----------
    arquivo_excel = BytesIO()
    with pd.ExcelWriter(arquivo_excel, engine="openpyxl") as writer:
        df_formatado.to_excel(writer, sheet_name="Dados completos", index=False)
        loja_mais_vendas_f.to_excel(writer, sheet_name="Total por loja", index=False)
        faturamento_bruto_f.to_excel(writer, sheet_name="Faturamento bruto", index=False)
        mais_vendido_loja_f.to_excel(writer, sheet_name="Mais vendido por loja", index=False)
        pd.DataFrame({"Produtos nao informados": [produto_nao_informado]}).to_excel(
            writer, sheet_name="Nao informados", index=False
        )

    st.download_button(
        "⬇️ Baixar planilha tratada (Excel)",
        arquivo_excel.getvalue(),
        file_name="vendas_loja.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )