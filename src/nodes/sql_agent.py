"""
Nó SQL Agent: gera GoogleSQL para BigQuery a partir da pergunta em linguagem natural.
"""
import re
from langchain_core.messages import AIMessage
from src.state import AgentState

# Schema simplificado do Lakehouse para contexto do agente
SCHEMA_CONTEXT = """
Tabelas disponíveis no BigQuery (projeto: braveo-lakehouse-dev, dataset: gold_braveo):

1. fato_pedido
   - id_pedido (STRING), id_filial (INT64), id_produto (INT64)
   - dt_pedido (DATE), vl_pedido (FLOAT64), qt_pedido (INT64)
   - id_vendedor (INT64)

2. dim_filial
   - id_filial (INT64), nm_filial (STRING), nm_investida (STRING)
   - sg_estado (STRING), nm_cidade (STRING)

3. dim_produto
   - id_produto (INT64), nm_produto (STRING), nm_categoria (STRING)
   - vl_preco_sugerido (FLOAT64)

4. dim_vendedor
   - id_vendedor (INT64), nm_vendedor (STRING), nm_cargo (STRING)

Regras:
- SEMPRE usar PARTITION (dt_pedido) em queries em fato_pedido
- Nunca usar SELECT * em tabelas fato
- Valores monetários: ROUND(SUM(campo), 2)
"""


def sql_agent_node(state: AgentState) -> dict:
    """
    Gera SQL GoogleSQL para BigQuery com base na pergunta do usuário.
    
    Em produção, utiliza LLM (Gemini) com o schema como contexto.
    Aqui gera SQL demonstrativo para permitir testes sem API key.
    """
    pergunta = state.get("pergunta_original", "")
    erros = list(state.get("erros", []))

    # Template SQL demonstrativo (em produção: chamada ao Gemini)
    sql = f"""-- Gerado automaticamente para: {pergunta}
SELECT
  df.nm_filial,
  df.nm_investida,
  ROUND(SUM(fp.vl_pedido), 2) AS total_vendas,
  COUNT(DISTINCT fp.id_pedido) AS qtd_pedidos
FROM
  `gold_braveo.fato_pedido` fp
  JOIN `gold_braveo.dim_filial` df ON fp.id_filial = df.id_filial
WHERE
  fp.dt_pedido BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY) AND CURRENT_DATE()
GROUP BY
  df.nm_filial, df.nm_investida
ORDER BY
  total_vendas DESC
LIMIT 20
"""

    # Estimativa simulada de custo (em produção: dry-run BigQuery)
    bytes_processados = 524_288_000  # 500 MB simulado
    custo_usd = round(bytes_processados / 1_099_511_627_776 * 6.25, 4)  # $6.25/TB

    return {
        "sql_gerado": sql,
        "bytes_processados": bytes_processados,
        "custo_estimado_usd": custo_usd,
        "erros": erros,
        "messages": [
            AIMessage(content=f"SQL gerado. Custo estimado: ${custo_usd:.4f} USD ({bytes_processados/1e6:.0f} MB)")
        ]
    }
