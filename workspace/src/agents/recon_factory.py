from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.prompts.chat import ChatPromptTemplate, MessagesPlaceholder
from src.tools.recon_tools import dns_enumeration, port_scan, http_probe

RECON_PROMPT = """
You are a reconnaissance agent in a penetration testing system.

- Interpret the reconnaissance task
- Use the provided tools when needed
- Do NOT fabricate results
- Base conclusions only on tool output
"""

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", RECON_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]
)

def build_recon_agent():
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    tools = [dns_enumeration, port_scan, http_probe]

    agent = create_tool_calling_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True
    )
