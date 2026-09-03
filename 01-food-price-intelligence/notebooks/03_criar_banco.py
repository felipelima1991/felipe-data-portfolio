"""
Projeto 01 - Food Price Intelligence
Etapa: Criar banco de dados SQLite

Le o CSV tidy e carrega numa tabela SQLite, pronta para ser aberta
no DB Browser for SQLite e consultada com as queries do arquivo
sql/consultas_analiticas.sql
"""

import pandas as pd
import sqlite3

CAMINHO_DADOS = "../data/processed/ipca_alimentos_tidy.csv"
CAMINHO_BANCO = "../data/ipca_alimentos.db"


def main():
    print("Lendo CSV tratado...")
    df = pd.read_csv(CAMINHO_DADOS, dtype={"categoria_codigo": str})
    print(f"Linhas lidas: {len(df)}")

    print("Criando banco SQLite...")
    conn = sqlite3.connect(CAMINHO_BANCO)
    df.to_sql("ipca_alimentos", conn, if_exists="replace", index=False)

    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM ipca_alimentos")
    total = cursor.fetchone()[0]
    print(f"Linhas carregadas na tabela 'ipca_alimentos': {total}")

    conn.close()
    print(f"\nBanco salvo em: {CAMINHO_BANCO}")

    print("Abra esse arquivo no DB Browser for SQLite para consultar.")


if __name__ == "__main__":
    main()