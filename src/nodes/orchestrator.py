"""
Nó Orquestrador: analisa a pergunta do usuário e decide qual agente acionar.
"""
from langchain_core.messages import HumanMessage, SystemMessage
from src.state import AgentState

SYSTEM_PROMPT = """Você é o Orquestrador de um sistema de análise de dados Lakehouse.
Sua função é analisar a pergunta do usuário e classificá-la em uma das categorias:
- 'sql': pergunta que requer consulta SQL ao BigQuery
- 'explicacao': pergunta conceitual que pode ser respondida sem SQL
- 'invalido': pergunta fora do escopo de analytics de dados

Responda SOMENTE com uma das palavras: sql, explicacao, invalido.
Sem explicações adicionais."""


def orquestrador_node(state: AgentState) -> dict:
    """
    Nó orquestrador: classifica a intenção da pergunta e define o próximo nó.
    
    Em produção, chamaria um LLM real. Aqui usa heurística simples para
    permitir testes unitários sem API key.
    """
    pergunta = state.get("pergunta_original", "").lower()
    erros = list(state.get("erros", []))

    # Heurística de classificação (substituída por LLM em produção)
    palavras_sql = ["quantos", "total", "soma", "média", "listar", "mostrar",
                    "selecionar", "vendas", "clientes", "pedidos", "faturamento",
                    "how many", "sum", "count", "select", "query"]
    
    palavras_invalidas = ["piada", "receita", "futebol", "clima", "música"]

    if any(p in pergunta for p in palavras_invalidas):
        proximo = "invalido"
    elif any(p in pergunta for p in palavras_sql):
        proximo = "sql_agent"
    else:
        proximo = "sintese"

    return {
        "proximo_no": proximo,
        "erros": erros,
        "messages": [
            SystemMessage(content=f"Orquestrador classificou: '{proximo}'")
        ]
    }


def roteador(state: AgentState) -> str:
    """
    Função de roteamento condicional para o LangGraph.
    Retorna o nome do próximo nó com base no estado.
    """
    return state.get("proximo_no") or "sintese"
