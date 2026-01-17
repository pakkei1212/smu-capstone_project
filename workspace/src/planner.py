from dotenv import load_dotenv
from langchain.chat_models import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage, AIMessage
from src.schema import PentestState, TaskNode
from src.configs import PLANNER_SYSTEM_PROMPT
from src.state_serializer import StatePromptSerializer
import json

load_dotenv()  # Load environment variables from .env file if present

planner_llm = ChatOpenAI(
    model="gpt-4o-mini",  # replace as needed
    temperature=0
)

def global_planner(state: PentestState) -> PentestState:
    serializer = StatePromptSerializer()
    state_view = serializer.serialize(state)

    prompt = PLANNER_SYSTEM_PROMPT.replace(
        "{{PENTEST_STATE}}",
        state_view
    )

    messages = [
        SystemMessage(content=prompt)
    ]

    print("Planner Prompt:", messages[0].content)

    response = planner_llm.invoke(prompt)

    if isinstance(response, AIMessage):
        raw = json.loads(response.content)
        delta = TaskNode(**raw)
    else:
        delta = response  # already TaskNode

    print("Planner Task Delta:", delta)

    # Apply task delta (append-only)    
    for task in delta["add_tasks"]:
        if task["id"] in state["tasks"]:
            # Safety: never overwrite existing tasks
            continue

        state["tasks"][task["id"]] = TaskNode(
            id=task["id"],
            category=task["category"],
            description=task["description"],
            assigned_agent=task["assigned_agent"],
            target_asset=task["target_asset"],
            status="pending",
            depends_on=task["depends_on"],
            produced_assets=[]
        )

    state["history"].append(
        f"Planner added {len(delta['add_tasks'])} task(s)"
    )

    return state
