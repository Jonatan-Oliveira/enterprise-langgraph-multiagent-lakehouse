# 🤖 Enterprise LangGraph Multiagente Lakehouse

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0+-orange?logo=langchain)](https://langchain-ai.github.io/langgraph/)
[![BigQuery](https://img.shields.io/badge/BigQuery-GoogleSQL-4285F4?logo=google-cloud)](https://cloud.google.com/bigquery)
[![Gemini](https://img.shields.io/badge/LLM-Gemini_1.5_Pro-8E44AD?logo=google)](https://ai.google.dev/)
[![Tests](https://img.shields.io/badge/pytest-19%20passed-brightgreen?logo=pytest)](tests/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> **Pipeline multiagente enterprise** construído com **LangGraph** para análise de dados em **Lakehouse BigQuery**, com **Human-in-the-Loop** automático quando o custo de queries ultrapassa thresholds configuráveis.

**Autor:** [Jonatan Oliveira](https://www.linkedin.com/in/jonatanoliveirap/) | [Linktree](https://linktr.ee/jonatanoliveiradev)

---

## 🏗️ Arquitetura do Pipeline

```mermaid
flowchart TD
    A([START]) --> B[🎯 Orquestrador\nClassifica intenção]
    B -->|sql| C[🛢️ SQL Agent\nGera GoogleSQL + dry-run cost]
    B -->|invalido| G[🚫 Nó Inválido\nFora do escopo]
    B -->|explicacao| F[📝 Síntese\nResposta direta]
    C --> D[🛡️ Guardrail\nVerifica custo + partição + fan-out]
    D -->|custo ok| F
    D -->|custo alto| E[👤 Human-in-Loop\nAprova ou rejeita]
    E -->|aprovado| F
    F --> H([END])
    G --> H

    style A fill:#2ecc71,color:#fff
    style H fill:#e74c3c,color:#fff
    style E fill:#f39c12,color:#fff
    style D fill:#8e44ad,color:#fff
```

---

## ✨ Funcionalidades

| Recurso | Descrição |
|---|---|
| 🎯 **Orquestrador inteligente** | Classifica perguntas em SQL, explicação ou fora do escopo |
| 🛢️ **SQL Agent** | Gera GoogleSQL válido com particionamento e joins corretos |
| 🛡️ **Guardrail automático** | Bloqueia queries sem partição em tabelas fato, detecta fan-out |
| 👤 **Human-in-the-Loop** | Pausa o pipeline para aprovação quando custo > \$1 USD |
| 📊 **Estimativa de custo** | Dry-run BigQuery antes de qualquer execução real |
| 📝 **Síntese executiva** | Resposta em PT-BR para usuários de negócio |

---

## 📁 Estrutura do Projeto

```
enterprise-langgraph-multiagent-lakehouse/
├── src/
│   ├── state.py                    # AgentState (TypedDict LangGraph)
│   ├── graph.py                    # Grafo StateGraph compilado
│   ├── human_in_the_loop.py        # Lógica de aprovação humana
│   └── nodes/
│       ├── orchestrator.py         # Classificação de intenção
│       ├── sql_agent.py            # Geração de GoogleSQL
│       ├── guardrail_node.py       # Verificação de custo e qualidade
│       └── synthesis_node.py       # Síntese de resposta final
├── tests/
│   └── test_graph.py               # 18 testes unitários e de integração
├── examples/
│   └── run_pipeline.py             # Demo com Rich output
├── requirements.txt
└── pyproject.toml
```

---

## 🚀 Como Executar

### Pré-requisitos

```bash
pip install -r requirements.txt
```

### Configurar variáveis de ambiente

```bash
# Crie um arquivo .env (nunca commitar)
GOOGLE_API_KEY=sua_chave_gemini
BIGQUERY_PROJECT=seu_projeto_bq
CUSTO_THRESHOLD_USD=1.00
```

### Rodar o demo

```bash
python examples/run_pipeline.py
```

### Rodar os testes

```bash
pytest tests/ -v
```

---

## 🧪 Testes

```
tests/test_graph.py::TestOrquestrador::test_pergunta_sql_roteada_para_sql_agent PASSED
tests/test_graph.py::TestOrquestrador::test_pergunta_invalida_roteada_para_invalido PASSED
tests/test_graph.py::TestOrquestrador::test_pergunta_generica_vai_para_sintese PASSED
tests/test_graph.py::TestOrquestrador::test_roteador_retorna_proximo_no PASSED
tests/test_graph.py::TestOrquestrador::test_roteador_default_sintese PASSED
tests/test_graph.py::TestSQLAgent::test_gera_sql_com_particionamento PASSED
tests/test_graph.py::TestSQLAgent::test_calcula_custo_estimado PASSED
tests/test_graph.py::TestSQLAgent::test_adiciona_mensagem_ao_estado PASSED
tests/test_graph.py::TestGuardrail::test_query_barata_aprovada_sem_revisao PASSED
tests/test_graph.py::TestGuardrail::test_query_cara_requer_aprovacao PASSED
tests/test_graph.py::TestGuardrail::test_query_sem_particao_bloqueada PASSED
tests/test_graph.py::TestGuardrail::test_roteador_ok_vai_para_sintese PASSED
tests/test_graph.py::TestGuardrail::test_roteador_caro_vai_para_human PASSED
tests/test_graph.py::TestSintese::test_gera_resposta_com_sql PASSED
tests/test_graph.py::TestSintese::test_gera_resposta_com_erros PASSED
tests/test_graph.py::TestSintese::test_invalido_node_responde_fora_escopo PASSED
tests/test_graph.py::TestHumanInLoop::test_aprova_em_modo_demo PASSED
tests/test_graph.py::TestGrafoCompleto::test_pipeline_completo_pergunta_sql PASSED
tests/test_graph.py::TestGrafoCompleto::test_pipeline_completo_pergunta_invalida PASSED
```

---

## 🔧 Tecnologias

- **[LangGraph](https://langchain-ai.github.io/langgraph/)** — Orquestração de agentes com grafo de estados
- **[LangChain Google GenAI](https://github.com/langchain-ai/langchain-google)** — Integração com Gemini
- **[Google BigQuery](https://cloud.google.com/bigquery)** — Data Warehouse principal
- **[Pydantic v2](https://docs.pydantic.dev/)** — Validação de estado tipado
- **[Rich](https://github.com/Textualize/rich)** — Interface de terminal

---

## 🔐 Segurança

- Nenhuma credencial no código — use variáveis de ambiente (`.env`)
- Guardrail automático impede queries sem partição em produção
- Human-in-the-Loop obrigatório para queries com custo > threshold
- `.gitignore` bloqueia `.env`, `credentials/` e `secrets/`
