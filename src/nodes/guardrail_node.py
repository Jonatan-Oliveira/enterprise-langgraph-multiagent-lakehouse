"""
Nó Guardrail: verifica custo, fan-out e qualidade do SQL antes da execução.
Aplica Human-in-the-Loop quando custo ultrapassa threshold.
"""
from langchain_core.messages import AIMessage
from src.state import AgentState

# Threshold de custo para aprovação humana (em produção: configurável via env)
CUSTO_THRESHOLD_USD = 1.00
BYTES_THRESHOLD = 1_073_741_824  # 1 GB


def guardrail_node(state: AgentState) -> dict:
    """
    Verifica se a query gerada é segura para execução.
    
    Checks realizados:
    1. Custo estimado acima do threshold → requer aprovação humana
    2. Query sem filtro de partição → bloqueia
    3. SELECT * em tabelas fato → alerta
    """
    sql = state.get("sql_gerado", "")
    custo = state.get("custo_estimado_usd", 0.0)
    bytes_proc = state.get("bytes_processados", 0)
    erros = list(state.get("erros", []))
    precisa_aprovacao = False
    alertas = []

    # Check 1: custo alto
    if custo > CUSTO_THRESHOLD_USD or bytes_proc > BYTES_THRESHOLD:
        precisa_aprovacao = True
        alertas.append(
            f"⚠️  CUSTO ELEVADO: ${custo:.4f} USD ({bytes_proc/1e9:.2f} GB). "
            f"Threshold: ${CUSTO_THRESHOLD_USD} USD. Aprovação humana necessária."
        )

    # Check 2: ausência de filtro de partição em fato_
    if "fato_" in sql.lower() and "dt_pedido" not in sql.lower():
        erros.append("ERRO CRÍTICO: query em tabela fato sem filtro de partição (dt_pedido)")
        precisa_aprovacao = True

    # Check 3: SELECT * em fato
    import re
    if re.search(r"SELECT\s+\*", sql, re.IGNORECASE) and "fato_" in sql.lower():
        alertas.append("⚠️  ALERTA: SELECT * detectado em tabela fato. Recomenda-se projeção explícita.")

    status = "APROVADO" if not precisa_aprovacao else "AGUARDANDO APROVAÇÃO HUMANA"
    msg = f"Guardrail: {status}. Alertas: {len(alertas)}. Erros críticos: {len([e for e in erros if 'CRÍTICO' in e])}"

    return {
        "precisa_aprovacao_humana": precisa_aprovacao,
        "erros": erros,
        "messages": [AIMessage(content=msg + ("\n" + "\n".join(alertas) if alertas else ""))]
    }


def roteador_guardrail(state: AgentState) -> str:
    """
    Roteia para human_in_loop ou diretamente para síntese.
    """
    if state.get("precisa_aprovacao_humana", False):
        return "human_in_loop"
    return "sintese"
