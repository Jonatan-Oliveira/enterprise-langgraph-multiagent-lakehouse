"""
Testes do pipeline multiagente LangGraph.
Todos os testes rodam sem API key (mocks de LLM).
"""
import pytest
from src.state import AgentState
from src.nodes.orchestrator import orquestrador_node, roteador
from src.nodes.sql_agent import sql_agent_node
from src.nodes.guardrail_node import guardrail_node, roteador_guardrail
from src.nodes.synthesis_node import sintese_node, invalido_node
from src.human_in_the_loop import human_in_loop_node
from src.graph import build_graph


def make_state(**kwargs) -> AgentState:
    """Helper: cria estado com defaults."""
    defaults = {
        "messages": [],
        "pergunta_original": "",
        "sql_gerado": None,
        "custo_estimado_usd": None,
        "bytes_processados": None,
        "precisa_aprovacao_humana": False,
        "resposta_final": None,
        "proximo_no": None,
        "erros": [],
    }
    defaults.update(kwargs)
    return defaults  # type: ignore


class TestOrquestrador:
    def test_pergunta_sql_roteada_para_sql_agent(self):
        state = make_state(pergunta_original="quantos pedidos foram feitos hoje?")
        result = orquestrador_node(state)
        assert result["proximo_no"] == "sql_agent"

    def test_pergunta_invalida_roteada_para_invalido(self):
        state = make_state(pergunta_original="me conta uma piada")
        result = orquestrador_node(state)
        assert result["proximo_no"] == "invalido"

    def test_pergunta_generica_vai_para_sintese(self):
        state = make_state(pergunta_original="o que é um lakehouse?")
        result = orquestrador_node(state)
        assert result["proximo_no"] == "sintese"

    def test_roteador_retorna_proximo_no(self):
        state = make_state(proximo_no="sql_agent")
        assert roteador(state) == "sql_agent"

    def test_roteador_default_sintese(self):
        state = make_state(proximo_no=None)
        assert roteador(state) == "sintese"


class TestSQLAgent:
    def test_gera_sql_com_particionamento(self):
        state = make_state(pergunta_original="total de vendas por filial")
        result = sql_agent_node(state)
        assert result["sql_gerado"] is not None
        assert "dt_pedido" in result["sql_gerado"]

    def test_calcula_custo_estimado(self):
        state = make_state(pergunta_original="listar pedidos")
        result = sql_agent_node(state)
        assert result["custo_estimado_usd"] is not None
        assert result["custo_estimado_usd"] >= 0

    def test_adiciona_mensagem_ao_estado(self):
        state = make_state(pergunta_original="soma de faturamento")
        result = sql_agent_node(state)
        assert len(result["messages"]) > 0


class TestGuardrail:
    def test_query_barata_aprovada_sem_revisao(self):
        state = make_state(
            sql_gerado="SELECT id_filial, SUM(vl_pedido) FROM fato_pedido WHERE dt_pedido = '2024-01-01' GROUP BY 1",
            custo_estimado_usd=0.001,
            bytes_processados=1_000_000,
        )
        result = guardrail_node(state)
        assert result["precisa_aprovacao_humana"] is False

    def test_query_cara_requer_aprovacao(self):
        state = make_state(
            sql_gerado="SELECT id_filial FROM fato_pedido WHERE dt_pedido > '2020-01-01'",
            custo_estimado_usd=5.00,
            bytes_processados=2_000_000_000,
        )
        result = guardrail_node(state)
        assert result["precisa_aprovacao_humana"] is True

    def test_query_sem_particao_bloqueada(self):
        state = make_state(
            sql_gerado="SELECT id_filial FROM gold_braveo.fato_pedido GROUP BY 1",
            custo_estimado_usd=0.01,
            bytes_processados=10_000,
        )
        result = guardrail_node(state)
        assert any("partição" in e.lower() or "particao" in e.lower() or "partition" in e.lower()
                   for e in result["erros"])

    def test_roteador_ok_vai_para_sintese(self):
        state = make_state(precisa_aprovacao_humana=False)
        assert roteador_guardrail(state) == "sintese"

    def test_roteador_caro_vai_para_human(self):
        state = make_state(precisa_aprovacao_humana=True)
        assert roteador_guardrail(state) == "human_in_loop"


class TestSintese:
    def test_gera_resposta_com_sql(self):
        state = make_state(
            pergunta_original="vendas do mês",
            sql_gerado="SELECT SUM(vl_pedido) FROM fato_pedido WHERE dt_pedido >= '2024-01-01'",
            custo_estimado_usd=0.01,
            bytes_processados=10_000_000,
        )
        result = sintese_node(state)
        assert result["resposta_final"] is not None
        assert "sql" in result["resposta_final"].lower() or "SELECT" in result["resposta_final"]

    def test_gera_resposta_com_erros(self):
        state = make_state(
            pergunta_original="query ruim",
            sql_gerado=None,
            erros=["ERRO CRÍTICO: sem partição"],
        )
        result = sintese_node(state)
        assert "❌" in result["resposta_final"] or "problema" in result["resposta_final"].lower()

    def test_invalido_node_responde_fora_escopo(self):
        state = make_state(pergunta_original="me conta uma piada")
        result = invalido_node(state)
        assert "escopo" in result["resposta_final"].lower()


class TestHumanInLoop:
    def test_aprova_em_modo_demo(self, capsys):
        state = make_state(
            sql_gerado="SELECT * FROM fato_pedido",
            custo_estimado_usd=5.00,
            bytes_processados=5_000_000_000,
        )
        result = human_in_loop_node(state)
        assert result["precisa_aprovacao_humana"] is False
        captured = capsys.readouterr()
        assert "APROVAÇÃO HUMANA" in captured.out


class TestGrafoCompleto:
    def test_pipeline_completo_pergunta_sql(self):
        """Teste de integração: pergunta SQL percorre todo o grafo."""
        grafo = build_graph()
        estado_inicial = make_state(
            pergunta_original="quantos pedidos foram feitos no último mês?",
        )
        resultado = grafo.invoke(estado_inicial)
        assert resultado["resposta_final"] is not None
        assert len(resultado["messages"]) > 0

    def test_pipeline_completo_pergunta_invalida(self):
        """Teste de integração: pergunta inválida termina no nó invalido."""
        grafo = build_graph()
        estado_inicial = make_state(
            pergunta_original="qual é a piada do dia?",
        )
        resultado = grafo.invoke(estado_inicial)
        assert resultado["resposta_final"] is not None
        assert "escopo" in resultado["resposta_final"].lower()
