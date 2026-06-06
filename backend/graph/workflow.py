from langchain_core.runnables import RunnableLambda, RunnableParallel
from langgraph.graph import END, START, StateGraph

from agents.architecture_agent import run_architecture_agent
from agents.database_agent import run_database_agent
from agents.requirement_agent import run_requirement_agent
from agents.scaling_agent import run_scaling_agent
from agents.summary_agent import run_summary_agent
from models.state import DesignState


def run_parallel_agents(state):
    parallel = RunnableParallel(
        architecture=RunnableLambda(run_architecture_agent),
        database=RunnableLambda(run_database_agent),
        scaling=RunnableLambda(run_scaling_agent),
    )
    result = parallel.invoke(state)
    return {
        "architecture": result["architecture"]["architecture"],
        "database": result["database"]["database"],
        "scaling": result["scaling"]["scaling"],
    }


def build_graph():
    graph = StateGraph(DesignState)
    graph.add_node("requirement_agent", run_requirement_agent)
    graph.add_node("parallel_agents", run_parallel_agents)
    graph.add_node("summary_agent", run_summary_agent)

    graph.add_edge(START, "requirement_agent")
    graph.add_edge("requirement_agent", "parallel_agents")
    graph.add_edge("parallel_agents", "summary_agent")
    graph.add_edge("summary_agent", END)

    return graph.compile()

