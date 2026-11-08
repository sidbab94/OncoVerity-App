import pytest
from app.agent import onco_agent
from langchain_core.messages import HumanMessage, AIMessage

def test_agent_responds():
    """
    Test that the agent can take a human message and return an AI response.
    This verifies the basic wiring: Input -> Graph -> LLM -> Output.
    """
    # Arrange
    inputs = {"messages": [HumanMessage(content="Hello, are you online?")]}

    # Act
    result = onco_agent.invoke(inputs)

    # Assert
    # 1. Ensure we have messages in the state
    assert "messages" in result
    # 2. Ensure the last message is from the AI
    last_message = result["messages"][-1]
    assert isinstance(last_message, AIMessage)
    # 3. Ensure the response is not empty
    assert len(last_message.content) > 0

def test_agent_state_persistence():
    """
    Test that the agent maintains conversation history (via add_messages reducer).
    """
    # Arrange
    inputs = {"messages": [HumanMessage(content="My name is Dr. Smith.")]}

    # Act: First turn
    result_1 = onco_agent.invoke(inputs)

    # Act: Second turn - we send the state back in
    inputs_2 = result_1
    inputs_2["messages"].append(HumanMessage(content="What is my name?"))

    result_2 = onco_agent.invoke(inputs_2)

    # Assert
    last_message = result_2["messages"][-1]
    # The AI should be able to answer based on history
    assert "Smith" in last_message.content

def test_agent_persona():
    """
    TDD: The agent should identify itself as the OncoVerity oncology assistant.
    """
    # Arrange
    inputs = {"messages": [HumanMessage(content="Who are you?")]}
    
    # Act
    result = onco_agent.invoke(inputs)
    content = result["messages"][-1].content.lower()
    
    # Assert
    # The agent should mention its identity and specialty
    assert "oncoverity" in content or "oncology" in content
    assert "assistant" in content
