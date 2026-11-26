"""
Grafo LangGraph: orquestra o pipeline multiagente de Lakehouse Analytics.

Arquitetura:
  START
    ↓
  orquestrador ──────────────────┐
    ↓ (sql)       (invalido)     │
  sql_agent        invalido_node ←┘
    ↓
  guardrail
    ↓ (ok)      ↓ (custo alto)
  sintese   human_in_loop
    ↓               ↓
   END          sintese → END
"""
from langgraph.graph import StateGraph, START, END
from src.state import AgentState
from src.nodes.orchestrator import orquestrador_node, roteador
from src.nodes.sql_agent import sql_agent_node
from src.nodes.guardrail_node import guardrail_node, roteador_guardrail
from src.nodes.synthesis_node import sintese_node, invalido_node
from src.human_in_the_loop import human_in_loop_node


def build_graph() -> StateGraph:
    """
    Constrói e compila o grafo LangGraph do pipeline multiagente.
    
    Returns:
        CompiledGraph pronto para execução via .invoke() ou .stream()
    """
    builder = StateGraph(AgentState)

    # Adiciona nós
    builder.add_node("orquestrador", orquestrador_node)
    builder.add_node("sql_agent", sql_agent_node)
    builder.add_node("guardrail", guardrail_node)
    builder.add_node("sintese", sintese_node)
    builder.add_node("invalido", invalido_node)
    builder.add_node("human_in_loop", human_in_loop_node)

    # Fluxo principal
    builder.add_edge(START, "orquestrador")

    # Roteamento condicional do orquestrador
    builder.add_conditional_edges(
        "orquestrador",
        roteador,
        {
            "sql_agent": "sql_agent",
            "sintese": "sintese",
            "invalido": "invalido",
        }
    )

    # Após SQL → guardrail
    builder.add_edge("sql_agent", "guardrail")

    # Roteamento condicional do guardrail
    builder.add_conditional_edges(
        "guardrail",
        roteador_guardrail,
        {
            "sintese": "sintese",
            "human_in_loop": "human_in_loop",
        }
    )

    # Human-in-loop → síntese após aprovação
    builder.add_edge("human_in_loop", "sintese")

    # Terminais
    builder.add_edge("sintese", END)
    builder.add_edge("invalido", END)

    return builder.compile()


# Grafo compilado (singleton para reutilização)
graph = build_graph()
