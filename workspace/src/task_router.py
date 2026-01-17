from langgraph.graph import END
from src.schema import PentestState


def route_task(state: PentestState) -> str:
    task_id = state["current_task"]

    if task_id is None:
        return "END"

    return state["tasks"][task_id]["assigned_agent"]