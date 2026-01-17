from src.schema import PentestState
from src.agents.recon_factory import build_recon_agent
import re
import uuid

recon_executor = build_recon_agent()


def recon_agent(state: PentestState) -> PentestState:
    task_id = state["current_task"]

    print("ReconAgent executing task:", task_id)
    print(state)
    task = state["tasks"][task_id]

    target_asset = state["assets"][task["target_asset"]]
    target = target_asset["value"]

    result = recon_executor.invoke({
        "input": f"""
Task:
{task['description']}

Target:
{target}
"""
    })

    tool_outputs = result.get("intermediate_steps", [])

    produced_assets = []

    # --- Parse tool outputs deterministically ---
    for step in tool_outputs:
        tool_name, tool_result = step

        if tool_name == "dns_enumeration":
            hosts = set(
                re.findall(r"(\S+\." + re.escape(target) + r")",
                           tool_result.get("stdout", ""))
            )
            for host in hosts:
                hid = f"H-{uuid.uuid4().hex[:6]}"
                state["assets"][hid] = {
                    "id": hid,
                    "type": "host",
                    "value": host,
                    "discovered_by": task_id,
                    "metadata": {},
                    "services": []
                }
                produced_assets.append(hid)

        elif tool_name == "port_scan":
            for line in tool_result.get("stdout", "").splitlines():
                if "/tcp" in line and "open" in line:
                    port = int(line.split("/")[0])
                    sid = f"S-{uuid.uuid4().hex[:6]}"
                    state["assets"][sid] = {
                        "id": sid,
                        "type": "service",
                        "value": "http",
                        "host": task["target_asset"],
                        "port": port,
                        "protocol": "tcp",
                        "endpoints": [],
                        "discovered_by": task_id,
                        "metadata": {}
                    }
                    target_asset["services"].append(sid)
                    produced_assets.append(sid)

    # --- Update task ---
    task["status"] = "completed"
    task["produced_assets"] = produced_assets

    state["history"].append(
        f"ReconAgent completed {task_id} using tools"
    )

    return state
