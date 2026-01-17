from langgraph.graph import StateGraph, END
from src.schema import PentestState
from src.planner import global_planner
from src.agents.recon import recon_agent
from src.task_router import route_task
from src.router import router_node

graph = StateGraph(PentestState)

# Nodes
graph.add_node("Planner", global_planner)
graph.add_node("Router", router_node)
graph.add_node("ReconAgent", recon_agent)

# Edges
graph.set_entry_point("Planner")
graph.add_edge("Planner", "Router")

graph.add_conditional_edges(
    "Router",
    route_task,
    {
        "ReconAgent": "ReconAgent",
        "END": END
    }
)

graph.add_conditional_edges(
    "Planner",
    route_task,
    {
        "Router": "Planner",
        "END": END
    }
)

pentest_graph = graph.compile()
