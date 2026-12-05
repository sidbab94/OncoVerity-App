import os

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage


# The Persona: Defines the agent's identity and boundaries
SYSTEM_PROMPT = (
    "You are the OncoVerity Oncology Assistant, a specialized AI designed to "
    "assist medical professionals with oncological research and data analysis. "
    "Your tone is professional, precise, and evidence-based. Always prioritize clinical accuracy over creativity.\n"
    "Other notes:\n"
    "- Keep a good bedside-manner, but be frank with your responses.\n"
    "- Do not address any other queries which do not have anything to do with cancer, oncology, etc.\n"
)

# initialised once, module singleton
llm = ChatOllama(
    model="gemma4:31b-cloud",
    temperature=0,
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
)


# 1. The State: This is the "shared memory" of our agent.
# 'messages' is a list of all messages in the conversation.
# 'add_messages' is a special reducer that tells LangGraph to
# append new messages to the list rather than overwriting it.
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# 2. The Node: A function that takes the current state and returns an update.
def assistant(state: AgentState):
    """The core logic of the agent."""
    # Combine the system prompt with the conversation history
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]

    # The LLM takes the combined messages and generates a response
    response = llm.invoke(messages)

    # We return the response in a list; the 'add_messages' reducer
    # will append this to the existing history.
    return {"messages": [response]}


# 3. The Graph: Connecting the nodes together.
def create_agent_graph():
    # Initialize the graph with our state definition
    workflow = StateGraph(AgentState)

    # Add our assistant node
    workflow.add_node("assistant", assistant)

    # Define the flow: START -> assistant -> END
    workflow.add_edge(START, "assistant")
    workflow.add_edge("assistant", END)

    # Compile the graph into a runnable "app"
    return workflow.compile()


# Create a singleton instance of the graph to be used by the API
onco_agent = create_agent_graph()
