from pathlib import Path

import pandas as pd
import numpy as np

# Pasta "planilhas" ao lado deste arquivo (funciona de qualquer pasta onde o terminal esteja)
PASTA_PLANILHAS = Path(__file__).parent / "planilhas"

bruto = pd.read_csv(PASTA_PLANILHAS / "desafio_lojas_vendas.csv", sep="\x00", header=None, encoding="utf-8")

df = bruto[0].str.split(";", expand=True)
df.columns = df.iloc[0].str.strip()
df.columns.name = None
df = df.iloc[1:].reset_index(drop=True)

df = df.drop_duplicates(keep="first").reset_index(drop=True)
df = df.replace(r"^\s*$", np.nan, regex=True)


padronizar_data = pd.to_datetime(df["data_venda"], format="mixed", dayfirst=True, errors="coerce")
df["data_venda"] = padronizar_data.dt.strftime("%d/%m/%Y")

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

df.to_csv(PASTA_PLANILHAS / "vendas_loja.csv", index=False)
print(df)
