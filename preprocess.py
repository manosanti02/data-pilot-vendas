import pandas as pd

# 1. Ler o arquivo bruto
df = pd.read_csv('data/sales.csv')

# 2. Converter datas (coerce transforma qualquer data inválida em NaT)
df['data'] = pd.to_datetime(df['data'], errors='coerce')
df = df.dropna(subset=['data'])

# 3. Padronizar status (tudo minúsculo e sem espaços extras)
df['status'] = df['status'].str.strip().str.lower()

# 4. Remover duplicados
df = df.drop_duplicates()

# 5. Criar coluna de receita
df['receita'] = (df['quantidade'] * df['preco_unitario']).round(2)

# 6. Salvar o arquivo limpo com ';' e ',' como decimal
df.to_csv('data/sales_clean.csv', sep=';', decimal=',', index=False)

print(f"Arquivo limpo salvo! Linhas: {len(df)}")
print(df['status'].value_counts())
print(df.head())