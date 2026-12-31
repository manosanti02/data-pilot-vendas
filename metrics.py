import pandas as pd

DATA_PATH = "data/sales_clean.csv"


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"])
    return df


def _concluidos(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    filtrado = df[df["status"] == "concluido"]
    if categoria and categoria != "Todas":
        filtrado = filtrado[filtrado["categoria"] == categoria]
    return filtrado


def receita_total(df: pd.DataFrame, categoria: str | None = None) -> float:
    return round(float(_concluidos(df, categoria)["receita"].sum()), 2)


def total_pedidos(df: pd.DataFrame, categoria: str | None = None) -> int:
    return int(_concluidos(df, categoria)["pedido_id"].nunique())


def ticket_medio(df: pd.DataFrame, categoria: str | None = None) -> float:
    pedidos = total_pedidos(df, categoria)
    if pedidos == 0:
        return 0.0
    return round(receita_total(df, categoria) / pedidos, 2)


def clientes_unicos(df: pd.DataFrame, categoria: str | None = None) -> int:
    return int(_concluidos(df, categoria)["cliente_id"].nunique())


def taxa_cancelamento(df: pd.DataFrame, categoria: str | None = None) -> float:
    filtrado = df if not categoria or categoria == "Todas" else df[df["categoria"] == categoria]
    total = len(filtrado)
    if total == 0:
        return 0.0
    cancelados = (filtrado["status"] == "cancelado").sum()
    return round((cancelados / total) * 100, 2)


def receita_por_mes(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    concl = _concluidos(df, categoria).copy()
    concl["mes"] = concl["data"].dt.to_period("M").astype(str)
    return concl.groupby("mes", as_index=False)["receita"].sum().sort_values("mes")


if __name__ == "__main__":
    df = load_data()
    print(f"Receita total: R$ {receita_total(df):,.2f}")
    print(f"Pedidos concluídos: {total_pedidos(df)}")
    print(f"Ticket médio: R$ {ticket_medio(df):,.2f}")
    print(f"Clientes únicos: {clientes_unicos(df)}")
    print(f"Taxa de cancelamento: {taxa_cancelamento(df)}%")