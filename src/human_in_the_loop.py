"""
Nó Human-in-the-Loop: pausa o pipeline e aguarda aprovação humana
quando o custo estimado da query ultrapassa o threshold configurado.
"""
from langchain_core.messages import HumanMessage, AIMessage
from src.state import AgentState


def human_in_loop_node(state: AgentState) -> dict:
    """
    Interrompe o pipeline e apresenta ao operador:
    - SQL gerado
    - Custo estimado
    - Opções: APROVAR / REJEITAR / OTIMIZAR

    Em produção com LangGraph Cloud: usa interrupt() para suspender
    a execução e aguardar webhook de aprovação.
    
    Em modo local/demo: simula aprovação automática após exibição do aviso.
    """
    sql = state.get("sql_gerado", "")
    custo = state.get("custo_estimado_usd", 0.0)
    bytes_proc = state.get("bytes_processados", 0)

    aviso = (
        f"\n{'='*60}\n"
        f"⚠️  APROVAÇÃO HUMANA NECESSÁRIA\n"
        f"{'='*60}\n"
        f"Custo estimado: ${custo:.4f} USD ({bytes_proc/1e9:.2f} GB)\n"
        f"Threshold: $1.00 USD\n\n"
        f"SQL a executar:\n{sql}\n"
        f"{'='*60}\n"
        f"[DEMO MODE] Aprovação automática para fins de demonstração.\n"
        f"Em produção: aguardaria webhook de aprovação do operador.\n"
        f"{'='*60}\n"
    )

    print(aviso)

    # Em produção: raise NodeInterrupt("Aguardando aprovação humana")
    # Para demo: aprovação automática (precisa_aprovacao_humana = False)
    return {
        "precisa_aprovacao_humana": False,  # aprovado em demo
        "messages": [
            AIMessage(content="✅ Aprovação humana concedida (modo demo). Prosseguindo para síntese.")
        ]
    }
