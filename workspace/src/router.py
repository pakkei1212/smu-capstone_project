from src.schema import PentestState


def router_node(state: PentestState) -> PentestState:
    print("ROUTER NODE EXECUTING")

    for task in state["tasks"].values():
        if task["status"] != "pending":
            continue

        # dependency guard
        if any(
            state["tasks"][dep]["status"] != "completed"
            for dep in task.get("depends_on", [])
        ):
            continue

        state["current_task"] = task["id"]
        state["history"].append(
            f"Router selected task {task['id']}"
        )
        return state

    # no runnable tasks
    state["current_task"] = None
    state["history"].append("Router found no runnable tasks")
    return state
