"""
Projeto 01 - Food Price Intelligence
Etapa: Coleta de dados via API SIDRA (IBGE) - Tabela 7060 (IPCA)
"""

import requests
import pandas as pd

URL = (
    "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/all/p/all/"
    "c315/7171,7172,7173,7175,7176,7184,7185,7187,7188,7190,7191,7195,7200,"
    "7201,7202,7203,7204,7206,7209,7210,7212,7215,7216,7219,7220,7221,7230,"
    "7233,7241,7242,7244,7245,7246,7248,7249,7253,7254,7255,7256,7257,7258,"
    "7259,7260,7262,7263,7265,7266,7267,7268,7269,7270,7271,7272,7275,7276,"
    "7279,7280,7281,7283,7285,7287,7288,7290,7291,7292,7293,7294,7295,7296,"
    "7298,7299,7300,7301,7302,7335,7336,7339,7341,7343,7347,7349,7355,7356,"
    "7358,7359,7367,7368,7372,7373,7375,7376,7377,7378,7380,7384,7385,7386,"
    "7389,7390,7392,7393,7396,7397,7399,7432,7433,7434,7435,7438,7440,7443,"
    "7444,12222,12224,12294,12304,12305,12379,12393,12394,12395,12396,47617,"
    "47618,47619,47620,47621,47627,47628,47630,47631,47632,47633,101448,"
    "107608,107609,107611,107617,107618,107619,107621,107633/d/v63%202,"
    "v66%204,v69%202,v2265%202"
)


def coletar_dados_ipca(url):
    print("Fazendo requisição à API do SIDRA...")
    resposta = requests.get(url, timeout=60)
    resposta.raise_for_status()
    dados_json = resposta.json()
    print(f"Registros recebidos (incluindo cabeçalho): {len(dados_json)}")
    df = pd.DataFrame(dados_json[1:])

    return df


def limpar_dados(df):
    colunas_relevantes = {
        "D2N": "indicador",
        "D3C": "mes_codigo",
        "D3N": "mes_nome",
        "D4C": "categoria_id_sidra",
        "D4N": "categoria_bruta",
        "V": "valor",
    }
    df_limpo = df[list(colunas_relevantes.keys())].rename(columns=colunas_relevantes)

    split_categoria = df_limpo["categoria_bruta"].str.split(".", n=1, expand=True)
    df_limpo["categoria_codigo"] = split_categoria[0]
    df_limpo["categoria_nome"] = split_categoria[1]

    df_limpo["valor"] = df_limpo["valor"].replace("..", pd.NA)
    df_limpo["valor"] = (
        df_limpo["valor"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .replace("nan", pd.NA)
    )
    df_limpo["valor"] = pd.to_numeric(df_limpo["valor"], errors="coerce")
    df_limpo["mes_codigo"] = df_limpo["mes_codigo"].astype(int)

    def nivel_hierarquico(codigo):
        tamanho = len(codigo)
        if tamanho <= 2:
            return "grupo"

        elif tamanho <= 4:
            return "subgrupo"
        else:
            return "item"

    df_limpo["nivel_hierarquico"] = df_limpo["categoria_codigo"].apply(nivel_hierarquico)

    df_limpo = df_limpo[[
        "indicador", "mes_codigo", "mes_nome",
        "categoria_codigo", "categoria_nome", "nivel_hierarquico",
        "valor", "categoria_id_sidra",
    ]]

    return df_limpo


def main():
    df_bruto = coletar_dados_ipca(URL)

    print("\nAmostra dos dados brutos (colunas retornadas pela API):")
    print(df_bruto.columns.tolist())
    print(df_bruto.head(3))

    df_limpo = limpar_dados(df_bruto)

    print(f"\nTotal de linhas após limpeza: {len(df_limpo)}")
    print(f"Categorias únicas: {df_limpo['categoria_codigo'].nunique()}")
    print(f"Indicadores únicos: {df_limpo['indicador'].unique().tolist()}")
    print(f"Período: {df_limpo['mes_nome'].iloc[0]} até {df_limpo['mes_nome'].iloc[-1]}")

    caminho_bruto = "../data/raw/ipca_alimentos_bruto.csv"
    caminho_processado = "../data/processed/ipca_alimentos_tidy.csv"


    df_bruto.to_csv(caminho_bruto, index=False, encoding="utf-8-sig")
    df_limpo.to_csv(caminho_processado, index=False, encoding="utf-8-sig")

    print(f"\nSalvo em: {caminho_bruto}")
    print(f"Salvo em: {caminho_processado}")


if __name__ == "__main__":
    main()