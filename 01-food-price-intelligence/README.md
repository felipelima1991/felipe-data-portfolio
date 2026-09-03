
---

## O que foi feito

### 1. Coleta de dados (API)
Em vez de baixar CSV manualmente pelo navegador do SIDRA, o projeto consome os dados **diretamente via API**, com tratamento de erros e reprodutibilidade total (rodar o script sempre traz os dados mais recentes).

### 2. Limpeza e tratamento
- Conversão de formato "wide" (mês em coluna) para "tidy" (uma linha por observação) — já entregue nesse formato pela própria API
- Tratamento de valores ausentes (`".."` → `NaN`)
- Conversão de separador decimal
- Classificação hierárquica automática (grupo / subgrupo / item) a partir do código da categoria

### 3. Análise exploratória (EDA)
Três gráficos respondendo as perguntas centrais do projeto: maiores altas/quedas, maior volatilidade, e evolução temporal comparando alimentação no domicílio vs. fora do domicílio.

### 4. SQL
Banco SQLite com 5 queries analíticas, incluindo cálculo manual de desvio padrão (SQLite não tem `STDEV` nativo) usando CTE e `SQRT(SUM(...))`.

### 5. Dashboard (Power BI)
4 visuais interativos conectados via Power Query, com medidas DAX para os indicadores principais.

---

## Bugs encontrados e corrigidos (aprendizados técnicos)

Documentar isso é importante: mostra que o processo de dados raramente é "direto", e a capacidade de identificar/corrigir inconsistências é tão importante quanto escrever o código inicial.

| # | Problema | Causa | Correção |
|---|---|---|---|
| 1 | Categorias com nome repetido (`Cerveja`, `Vinho`, `Sorvete`...) | O IBGE rastreia o mesmo produto separadamente para consumo "no domicílio" e "fora do domicílio" — nomes iguais, códigos diferentes | Passei a agrupar por `categoria_codigo` (único) em vez de `categoria_nome`, e criei um rótulo desambiguado para os gráficos |
| 2 | Código hierárquico da categoria vinha errado | A API retorna um ID interno (ex: `7173`) separado do código hierárquico real (ex: `1101002`), que vem embutido dentro do campo de nome (`"1101002.Arroz"`) | Separação do código e nome via `.split(".")` antes de classificar o nível hierárquico |
| 3 | Desvio padrão do SQL não batia com o Python | SQLite não tem `STDEV` nativo; o cálculo manual inicial usava a fórmula populacional (÷N) em vez de amostral (÷N-1), igual ao pandas | Reescrita da query com CTE, usando `SQRT(SUM((x-media)²)/(n-1))` |
| 4 | Valores do Power BI vieram multiplicados por 100 (ex: `7.514` em vez de `75,14`) | O Power Query interpretou o CSV usando localidade Português (Brasil), onde ponto = separador de milhar, corrompendo o decimal antes mesmo da correção de localidade rodar | Refeita a conversão de tipo direto do texto original, usando "Alterar Tipo com Localidade" → Inglês (Estados Unidos), numa única etapa |
| 5 | Formatação de porcentagem duplicando a escala | Uma medida DAX foi acidentalmente marcada com formato "Porcentagem" em cima de um valor que já representava porcentagem, multiplicando por 100 de novo | Medida recriada do zero com formato "Número Decimal" |

---

## Principais insights

- **Hortifrutis dominam os dois extremos**: Cenoura (+75% em 12 meses) liderou as altas; Abobrinha (-31%) liderou as quedas — reflexo direto de safra e sazonalidade
- **Itens perecíveis são muito mais voláteis que industrializados**: limão, pepino e tomate têm desvio padrão 2-3x maior que itens como biscoito ou chocolate
- **"Alimentação no domicílio" é muito mais volátil que "fora do domicílio"**: o preço de mercado chegou a 19% de inflação acumulada em 2021 e ficou negativo em 2023, enquanto o preço de restaurante se manteve numa faixa mais estável (0-8%) — reflete a velocidade de repasse de preço diferente entre varejo e food service

---

## Como reproduzir

```bash
# 1. Coletar dados
cd notebooks
python 01_coleta_dados.py

# 2. Gerar gráficos EDA
python 02_analise_exploratoria.py

# 3. Criar banco SQLite
python 03_criar_banco.py

# 4. Abrir sql/consultas_analiticas.sql no DB Browser for SQLite
# 5. Abrir dashboard/food_price_intelligence.pbix no Power BI Desktop
```

---

## Autor

Felipe Oliveira de Lima — [LinkedIn](https://linkedin.com/in/felipelima1991) · Profissional em transição de Qualidade e Segurança dos Alimentos para Data Analytics.