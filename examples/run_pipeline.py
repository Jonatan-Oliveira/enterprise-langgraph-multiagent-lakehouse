"""
Exemplo de execução do pipeline multiagente LangGraph.
Execute: python examples/run_pipeline.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from src.graph import graph

console = Console()

PERGUNTAS_DEMO = [
    "Qual o total de vendas por filial nos últimos 30 dias?",
    "Quantos pedidos foram feitos por investida no mês atual?",
    "Qual é a piada do dia? (fora do escopo)",
]


def executar_pipeline(pergunta: str) -> None:
    console.print(f"\n[bold cyan]📊 Pergunta:[/bold cyan] {pergunta}\n")

    estado_inicial = {
        "messages": [],
        "pergunta_original": pergunta,
        "sql_gerado": None,
        "custo_estimado_usd": None,
        "bytes_processados": None,
        "precisa_aprovacao_humana": False,
        "resposta_final": None,
        "proximo_no": None,
        "erros": [],
    }

    resultado = graph.invoke(estado_inicial)

    # Exibe resposta final
    console.print(Panel(
        Markdown(resultado.get("resposta_final", "Sem resposta")),
        title="🤖 Resposta do Agente",
        border_style="green" if not resultado.get("erros") else "red"
    ))

    # Métricas
    table = Table(title="📈 Métricas do Pipeline", show_header=True)
    table.add_column("Métrica", style="cyan")
    table.add_column("Valor", style="green")
    table.add_row("Nós percorridos", str(len(resultado.get("messages", []))))
    table.add_row("Custo estimado", f"${resultado.get('custo_estimado_usd', 0):.4f} USD")
    table.add_row("Dados processados", f"{(resultado.get('bytes_processados', 0) or 0)/1e6:.0f} MB")
    table.add_row("Erros", str(len(resultado.get("erros", []))))
    console.print(table)


if __name__ == "__main__":
    console.print(Panel(
        "[bold]Enterprise LangGraph Multiagente Lakehouse[/bold]\n"
        "Pipeline de Analytics com Human-in-the-Loop",
        title="🚀 Demo",
        border_style="blue"
    ))

    for pergunta in PERGUNTAS_DEMO:
        executar_pipeline(pergunta)
        console.print("─" * 60)
