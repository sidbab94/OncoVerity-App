"""Graph structure and dependency-injection tests for OncoVerity's agent.

These tests avoid depending on the live `gemma4:31b-cloud` model whenever they can.
They use a fake LLM object so graph wiring can be checked deterministically.
"""

# pytest gives access to fixtures like `monkeypatch`.
import pytest

# `MagicMock` is a fake object that records every call made to it.
# We use it to replace the real LLM during tests.
from unittest.mock import MagicMock

# Import the pieces of the agent module that these tests inspect.
# `SYSTEM_PROMPT` is the persona text.
# `create_agent_graph` builds a fresh LangGraph state graph.
from app.agent import SYSTEM_PROMPT, create_agent_graph

# Real message types used in assertions.
# `HumanMessage` is user input.
# `AIMessage` is assistant output.
# `SystemMessage` is the injected persona instruction.
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage


def test_graph_wires_start_assistant_end():
    """The graph should contain the assistant node and connect START -> assistant -> END."""

    # Build a graph instance. Nothing is invoked yet, so no LLM call happens.
    graph = create_agent_graph()

    # `.get_graph()` exposes LangGraph's visual/wiring metadata.
    drawable_graph = graph.get_graph()

    # The node dictionary keys are node names. We expect "assistant" to exist.
    assert "assistant" in drawable_graph.nodes

    # `edges` is a list of Edge(source=..., target=...) objects.
    # Flatten (source, target) into tuples so assertions read clearly.
    edges = {(edge.source, edge.target) for edge in drawable_graph.edges}

    # START should lead into the assistant node.
    assert ("__start__", "assistant") in edges

    # Assistant should lead into END.
    assert ("assistant", "__end__") in edges


def test_assistant_prepends_system_prompt_once(monkeypatch):
    """When the assistant runs, it should call the LLM with SYSTEM_PROMPT exactly once."""

    # Create a fake LLM. It behaves like an object with an `.invoke()` method,
    # but it never contacts Ollama.
    fake_llm = MagicMock()

    # Tell the fake LLM what `invoke()` should return.
    # This imitates a successful assistant response.
    fake_llm.invoke.return_value = AIMessage("ok")

    # Replace `app.agent.llm` with the fake for the duration of this test.
    # LangGraph calls the assistant function, which reads `llm` from module scope.
    monkeypatch.setattr("app.agent.llm", fake_llm)

    # Build and run the graph with one user message.
    graph = create_agent_graph()
    result = graph.invoke({"messages": [HumanMessage("what is carcinoma?")]})

    # Assertions:
    # 1. Graph ran to completion and returned state.
    assert "messages" in result

    # 2. The final message should be the fake LLM's response.
    assert result["messages"][-1].content == "ok"

    # Check that the fake LLM was called exactly once.
    assert fake_llm.invoke.call_count == 1

    # Retrieve the exact list of messages passed to `fake_llm.invoke(...)`.
    # We use call_args.args[0] because `invoke(messages)` was called positionally.
    sent_messages = fake_llm.invoke.call_args.args[0]

    # The first sent message must be the persona/system instruction.
    assert isinstance(sent_messages[0], SystemMessage)

    # The persona text passed to the model must match the one source of truth.
    assert sent_messages[0].content == SYSTEM_PROMPT

    # There should be exactly one SystemMessage, even if the conversation runs again.
    system_message_count = sum(
        isinstance(message, SystemMessage) for message in sent_messages
    )
    assert system_message_count == 1

    # The same conversation should contain both the system prompt and user input.
    human_messages = [
        message for message in sent_messages if isinstance(message, HumanMessage)
    ]
    assert len(human_messages) == 1
    assert human_messages[0].content == "what is carcinoma?"


def test_system_prompt_enforces_oncology_boundary():
    """The system prompt text itself should enforce the oncology-only boundary."""

    # Convert to lowercase for case-insensitive checks.
    prompt = SYSTEM_PROMPT.lower()

    # The persona identifies itself as an oncology assistant.
    assert "oncology" in prompt

    # The persona explicitly refuses unrelated queries.
    assert "do not address any other queries" in prompt
    assert "cancer" in prompt or "oncology" in prompt
    assert "assistant" in prompt
