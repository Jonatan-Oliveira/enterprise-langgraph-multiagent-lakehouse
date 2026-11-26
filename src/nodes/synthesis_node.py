"""
Nó de Síntese: transforma o SQL e os resultados em resposta em linguagem natural.
"""
from langchain_core.messages import AIMessage
from src.state import AgentState


def sintese_node(state: AgentState) -> dict:
    """
    Gera resposta final em PT-BR consolidando:
    - SQL gerado
    - Métricas de custo
    - Resumo executivo para o usuário de negócio
    """
    pergunta = state.get("pergunta_original", "")
    sql = state.get("sql_gerado", "")
    custo = state.get("custo_estimado_usd", 0.0)
    bytes_proc = state.get("bytes_processados", 0)
    erros = state.get("erros", [])

    if erros:
        resposta = (
            f"❌ Não foi possível processar sua consulta com segurança.\n\n"
            f"**Problemas encontrados:**\n"
            + "\n".join(f"- {e}" for e in erros)
        )
    elif sql:
        resposta = (
            f"✅ **Consulta gerada com sucesso!**\n\n"
            f"**Sua pergunta:** {pergunta}\n\n"
            f"**SQL pronto para execução no BigQuery:**\n```sql\n{sql.strip()}\n```\n\n"
            f"**Estimativa de custo:** ${custo:.4f} USD ({bytes_proc/1e6:.0f} MB processados)\n\n"
            f"*Revise o SQL antes de executar em produção.*"
        )
    else:
        resposta = (
            f"ℹ️  Sua pergunta não requer uma consulta SQL direta ao Lakehouse.\n\n"
            f"**Pergunta:** {pergunta}\n\n"
            "Para análises de dados, reformule com métricas específicas "
            "(ex: 'total de vendas por filial no último mês')."
        )

    return {
        "resposta_final": resposta,
        "messages": [AIMessage(content=resposta)]
    }


def invalido_node(state: AgentState) -> dict:
    """
    Nó terminal para perguntas fora do escopo do sistema.
    """
    pergunta = state.get("pergunta_original", "")
    resposta = (
        f"⚠️  Pergunta fora do escopo do sistema de Analytics Lakehouse.\n\n"
        f"**Recebido:** '{pergunta}'\n\n"
        "Este agente responde apenas perguntas sobre dados do Lakehouse: "
        "vendas, faturamento, pedidos, filiais, produtos e indicadores operacionais."
    )
    return {
        "resposta_final": resposta,
        "messages": [AIMessage(content=resposta)]
    }
