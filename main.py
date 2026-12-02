# Biblioteca para manipular tabelas (DataFrames)
from pathlib import Path

import pandas as pd

# Pasta "planilhas" ao lado deste arquivo (funciona de qualquer pasta onde o terminal esteja)
PASTA_PLANILHAS = Path(__file__).parent / "planilhas"

# ---------- EXTRACT: leitura dos dados ----------
# Lê o CSV de vendas e guarda no DataFrame "df"
df = pd.read_csv(PASTA_PLANILHAS / "vendas_loja.csv", encoding="utf-8")


# ---------- TRANSFORM: criação das colunas calculadas (uma por venda) ----------
# Total da venda = preço x quantidade, menos o desconto
df["total venda"] = (df["preco_unitario"] * df["quantidade"]) - df["desconto_reais"]
# Faturamento bruto = preço x quantidade, sem descontar nada
df["faturamento bruto"] = df["preco_unitario"] * df["quantidade"]

# ---------- ANÁLISE 1: total vendido por loja ----------
loja_mais_vendas = (
    df[["loja", "total venda"]]              # pega só as colunas necessárias
    .groupby("loja", as_index=False)         # agrupa as vendas por loja
    .sum()                                   # soma o total de cada loja
    .sort_values(by="total venda", ascending=False)  # ordena da loja que mais vendeu para a que menos vendeu
    .reset_index(drop=True)                  # refaz o índice (0, 1, 2...) depois da ordenação
)

# ---------- ANÁLISE 2: faturamento bruto por loja ----------
faturamento_bruto = (
    df[["loja", "faturamento bruto"]]        # pega só loja e faturamento bruto
    .groupby("loja", as_index=False)         # agrupa por loja
    .sum()                                   # soma o faturamento de cada loja
    .sort_values(by="faturamento bruto", ascending=False)  # ordena do maior para o menor
    .reset_index(drop=True)                  # refaz o índice
)

# ---------- ANÁLISE 3: produto mais vendido de cada loja ----------
mais_vendido_loja = (
    df.groupby(["loja", "produto"], as_index=False)[["quantidade", "total venda"]]  # agrupa por loja + produto
    .sum()                                   # soma quantidade e total de cada produto em cada loja
    .sort_values(by=["quantidade"], ascending=False)  # ordena pela quantidade, maior primeiro
    .groupby("loja", as_index=False)         # agrupa de novo só por loja
    .first()                                 # fica com a primeira linha de cada loja (o produto mais vendido)
    .sort_values(by="quantidade", ascending=False)    # ordena as lojas pela quantidade do produto campeão
    .reset_index(drop=True)                  # refaz o índice
)

# ---------- QUALIDADE DOS DADOS ----------
# Conta quantas linhas têm o produto como "Não informado"
produto_nao_informado = int((df["produto"] == "Não informado").sum())

# ---------- FORMATAÇÃO EM R$ (apenas para apresentação) ----------
# Cópia do df para formatar sem estragar os números originais
df_formatado = df.copy()
# Lista das colunas que serão transformadas em moeda
colunas = ["preco_unitario", "desconto_reais", "faturamento bruto", "total venda"]


# Percorre cada coluna da lista e aplica o formato "R$1,234.56"
for col in colunas:
    df_formatado[col] = df_formatado[col].map("R${:,.2f}".format)

# Formata em R$ a coluna de valor de cada tabela de análise
loja_mais_vendas["total venda"] = loja_mais_vendas["total venda"].map("R${:,.2f}".format)
faturamento_bruto["faturamento bruto"] = faturamento_bruto["faturamento bruto"].map("R${:,.2f}".format)
mais_vendido_loja["total venda"] = mais_vendido_loja["total venda"].map("R${:,.2f}".format)

# ---------- LOAD: salvando tudo em um único arquivo Excel ----------
with pd.ExcelWriter(PASTA_PLANILHAS / "vendas_loja.xlsx") as writer:
    # Aba com todas as vendas já formatadas
    df_formatado.to_excel(writer, sheet_name="Dados completos", index=False)
    # Aba com o total vendido por loja
    loja_mais_vendas.to_excel(writer, sheet_name="Total por loja", index=False)
    # Aba com o faturamento bruto por loja
    faturamento_bruto.to_excel(writer, sheet_name="Faturamento bruto", index=False)
    # Aba com o produto mais vendido em cada loja
    mais_vendido_loja.to_excel(writer, sheet_name="Mais vendido por loja", index=False)
    # Aba com a contagem de produtos "Não informado" (criada como uma mini tabela de 1 valor)
    pd.DataFrame({"Produtos nao informados": [produto_nao_informado]}).to_excel(
        writer, sheet_name="Nao informados", index=False
    )
