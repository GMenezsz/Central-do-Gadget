
# Exercício 001: Tratamento e análise de vendas de lojas

Neste exercício eu trato um arquivo bruto de vendas de lojas (`desafio_lojas_vendas.csv`), que veio com a formatação bagunçada, e depois faço análises sobre os dados já limpos, exportando o resultado para Excel.

## Estrutura do projeto

```
ex001/
├── planilhas/
│   ├── desafio_lojas_vendas.csv   # arquivo bruto (entrada)
│   ├── vendas_loja.csv            # dados tratados (saída do tratamento_dados.py)
│   └── vendas_loja.xlsx           # resultado das análises (saída do main.py)
├── main.py                        # análises e exportação para Excel
└── tratamento_dados.py            # limpeza e padronização dos dados
```

## Ferramentas utilizadas

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- openpyxl (para salvar em Excel)

## Como funciona

### 1. `tratamento_dados.py`

Lê o arquivo bruto `desafio_lojas_vendas.csv`, limpa os dados e salva o resultado em `vendas_loja.csv`.

- Separa as colunas do arquivo bruto, que veio todo em uma única coluna
- Define a primeira linha como cabeçalho
- Remove linhas duplicadas
- Transforma textos vazios em valores nulos
- Padroniza a data de venda no formato `dd/mm/aaaa`
- Limpa o preço unitário (remove `R$` e espaços, troca vírgula por ponto) e converte para número
- Padroniza o ID da venda em maiúsculas
- Padroniza o nome das lojas (espaços extras removidos e iniciais maiúsculas)
- Padroniza o nome dos produtos e preenche os vazios com "Não informado"
- Converte a quantidade para número, usando 0 quando o valor é inválido

### 2. `main.py`

Lê o `vendas_loja.csv` já tratado e gera as análises.

- Calcula o **total da venda** (preço x quantidade - desconto) e o **faturamento bruto** (preço x quantidade)
- Ranking das lojas por total vendido
- Ranking das lojas por faturamento bruto
- Produto mais vendido em cada loja
- Contagem de vendas com produto "Não informado"
- Formata os valores em R$
- Salva tudo em `vendas_loja.xlsx`, com uma aba para cada resultado

## Como executar

1. Instale as dependências:

   ```bash
   pip install pandas numpy openpyxl
   ```
2. Rode o tratamento dos dados primeiro, pois ele gera o `vendas_loja.csv`:

   ```bash
   python tratamento_dados.py
   ```
3. Em seguida, rode as análises:

   ```bash
   python main.py
   ```

> Os caminhos dos arquivos são relativos à pasta onde o terminal está aberto. Se rodar de dentro da pasta `tech`, use `ex001/planilhas/...`; se rodar de dentro de `ex001`, use `planilhas/...`.

## Resultado

Ao final, a pasta `planilhas` terá:

- `vendas_loja.csv`: dados limpos, um registro por venda
- `vendas_loja.xlsx`: planilha com as abas "Dados completos", "Total por loja", "Faturamento bruto", "Mais vendido por loja" e "Nao informados"
