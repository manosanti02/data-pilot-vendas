# 📊 Data Pilot — Análise de Vendas com IA

Painel interativo em Python (**Streamlit** + **Plotly**) conectado a um agente de IA via **OpenRouter** com *function calling*.

A regra principal do projeto é simples: **o Python calcula os números, a IA apenas consulta as ferramentas e explica os resultados.**

## 🖥️ Funcionalidades
- **Painel de Vendas:** cards de métricas (receita total, pedidos concluídos, ticket médio, clientes únicos e taxa de cancelamento), filtro por categoria e gráfico de receita mensal.
- **Converse com os dados:** chat em linguagem natural integrado ao modelo gratuito do OpenRouter (`openrouter/free`), que chama as funções de métricas em tempo real.

## 📸 Prints do Projeto

### Painel de Vendas
![Painel de Vendas](image2.png)

### Converse com os dados
![Converse com os dados](image.png)

## ⚙️ Como executar localmente

1. Instale as dependências:
   ```bash
   pip install pandas plotly python-dotenv requests streamlit
   ```
2. Copie o arquivo `.env.example` para `.env` e adicione sua chave do OpenRouter:
   ```env
   OPENROUTER_API_KEY=sua_chave_aqui
   OPENROUTER_MODEL=openrouter/free
   ```
3. Gere a base tratada e inicie o app:
   ```bash
   py preprocess.py
   py -m streamlit run app.py
   ```
