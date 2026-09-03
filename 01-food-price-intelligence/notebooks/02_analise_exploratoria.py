"""
Projeto 01 - Food Price Intelligence
Etapa: Analise Exploratoria (EDA)

Le o CSV tidy gerado na etapa de coleta e gera 3 graficos:
1. Top 10 maiores altas e quedas (variacao acumulada em 12 meses, ultimo mes)
2. Top 15 itens mais volateis (desvio padrao da variacao mensal)
3. Evolucao temporal: Alimentacao no domicilio vs fora do domicilio
"""

import pandas as pd
import matplotlib.pyplot as plt

CAMINHO_DADOS = "../data/processed/ipca_alimentos_tidy.csv"
PASTA_SAIDA = "../dashboard/"


def carregar_dados():
    df = pd.read_csv(CAMINHO_DADOS, dtype={"categoria_codigo": str})
    return df


def criar_rotulo_desambiguado(df):
    """Alguns nomes de categoria se repetem (ex: 'Cerveja' existe tanto em
    'domicilio' quanto em 'fora do domicilio'). Aqui criamos um rotulo unico
    para nao misturar essas categorias nos graficos."""
    contagem_nomes = df.drop_duplicates("categoria_codigo")["categoria_nome"].value_counts()
    nomes_duplicados = contagem_nomes[contagem_nomes > 1].index.tolist()

    def rotulo(row):
        if row["categoria_nome"] in nomes_duplicados:
            contexto = "fora do domicílio" if row["categoria_codigo"].startswith("12") else "domicílio"

            return f"{row['categoria_nome']} ({contexto})"
        return row["categoria_nome"]

    df["categoria_rotulo"] = df.apply(rotulo, axis=1)
    return df


def grafico_altas_quedas(df):
    ultimo_mes = df["mes_codigo"].max()
    acum12m = df[
        (df["indicador"] == "IPCA - Variação acumulada em 12 meses")
        & (df["mes_codigo"] == ultimo_mes)
        & (df["nivel_hierarquico"] == "item")
    ].dropna(subset=["valor"])

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    top_alta = acum12m.nlargest(10, "valor").sort_values("valor")
    axes[0].barh(top_alta["categoria_rotulo"], top_alta["valor"], color="#c0392b")
    axes[0].set_title(f"Top 10 Maiores Altas\n(Var. acumulada 12 meses)")
    axes[0].set_xlabel("%")

    top_queda = acum12m.nsmallest(10, "valor").sort_values("valor", ascending=False)
    axes[1].barh(top_queda["categoria_rotulo"], top_queda["valor"], color="#27ae60")
    axes[1].set_title(f"Top 10 Maiores Quedas\n(Var. acumulada 12 meses)")
    axes[1].set_xlabel("%")

    plt.tight_layout()
    caminho = f"{PASTA_SAIDA}01_top_altas_quedas.png"
    plt.savefig(caminho, dpi=120)
    plt.close()
    print(f"Salvo: {caminho}")



def grafico_volatilidade(df):
    mensal = df[
        (df["indicador"] == "IPCA - Variação mensal") & (df["nivel_hierarquico"] == "item")
    ].dropna(subset=["valor"])

    vol = mensal.groupby("categoria_rotulo")["valor"].agg(["std", "count"]).reset_index()
    vol = vol[vol["count"] >= 60].sort_values("std", ascending=False).head(15)

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(vol["categoria_rotulo"][::-1], vol["std"][::-1], color="#8e44ad")
    ax.set_title("Top 15 Itens Mais Voláteis\n(Desvio padrão da variação mensal)")
    ax.set_xlabel("Desvio padrão (pontos percentuais)")
    plt.tight_layout()
    caminho = f"{PASTA_SAIDA}02_volatilidade.png"
    plt.savefig(caminho, dpi=120)
    plt.close()
    print(f"Salvo: {caminho}")


def grafico_evolucao_grupos(df):
    grupos = df[
        (df["indicador"] == "IPCA - Variação acumulada em 12 meses")
        & (df["nivel_hierarquico"] == "grupo")
    ].dropna(subset=["valor"])

    fig, ax = plt.subplots(figsize=(12, 6))
    ultimo_grupo_df = None
    for nome, grupo_df in grupos.groupby("categoria_nome"):
        grupo_df = grupo_df.sort_values("mes_codigo")
        ax.plot(grupo_df["mes_nome"], grupo_df["valor"], label=nome, marker=".")

        ultimo_grupo_df = grupo_df

    ax.set_title("Evolução da Inflação Alimentar (Acum. 12 meses)\nDomicílio vs Fora do Domicílio")
    ax.set_ylabel("%")
    ax.legend()
    step = max(1, len(ultimo_grupo_df) // 12)
    ax.set_xticks(range(0, len(ultimo_grupo_df), step))
    ax.set_xticklabels(ultimo_grupo_df["mes_nome"].iloc[::step], rotation=45, ha="right")
    plt.tight_layout()
    caminho = f"{PASTA_SAIDA}03_evolucao_grupos.png"
    plt.savefig(caminho, dpi=120)
    plt.close()
    print(f"Salvo: {caminho}")


def main():
    df = carregar_dados()
    df = criar_rotulo_desambiguado(df)

    print("Gerando gráficos...")
    grafico_altas_quedas(df)
    grafico_volatilidade(df)
    grafico_evolucao_grupos(df)
    print("\nConcluído! Confira os 3 arquivos .png na pasta dashboard/")


if __name__ == "__main__":
    main()