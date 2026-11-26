"""
Estado compartilhado entre todos os agentes do pipeline LangGraph.
"""
from typing import Annotated, Any, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    Estado central do pipeline multiagente de Lakehouse Analytics.
    
    Cada campo é atualizado por um nó específico do grafo. O campo
    `messages` utiliza o reducer `add_messages` do LangGraph para
    acumular mensagens de forma segura em execuções paralelas.
    """
    # Histórico de mensagens do agente (acumulativo)
    messages: Annotated[list, add_messages]

    # Pergunta original do usuário
    pergunta_original: str

    # SQL gerado pelo agente SQL
    sql_gerado: Optional[str]

    # Estimativa de custo da query em USD
    custo_estimado_usd: Optional[float]

    # Número de bytes processados (dry-run BigQuery)
    bytes_processados: Optional[int]

    # Flag: query precisa de aprovação humana
    precisa_aprovacao_humana: bool

    # Resposta final em linguagem natural
    resposta_final: Optional[str]

    # Roteamento: próximo nó a ser executado
    proximo_no: Optional[str]

    # Histórico de erros para debug
    erros: list[str]
