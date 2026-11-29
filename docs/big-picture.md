# OncoVerity Big Picture

This is a simplified UML-like component diagram for the current codebase.

```mermaid
flowchart TD
    USER["User / Medical Professional"]
    BROWSER["Browser UI"]

    subgraph FRONTEND["Frontend"]
        HTML["index.html<br/>page structure"]
        CSS["styles.css<br/>design tokens + layout"]
        JS["app.js<br/>events + fetch /chat"]
    end

    subgraph BACKEND["Backend (FastAPI)"]
        API["FastAPI app (app/main.py)"]
        ROUTE["POST /chat"]
        ADAPTER["chat_endpoint (adapter)"]
    end

    subgraph AGENT["LangGraph Agent"]
        STATE["AgentState<br/>messages with add_messages reducer"]
        GRAPH["onco_agent graph<br/>START -> assistant -> END"]
        ASSISTANT["assistant node<br/>prepends SystemMessage"]
        PERSONA["SYSTEM_PROMPT<br/>Oncology-only persona"]
        LLM["ChatOllama<br/>gemma4:31b-cloud, temperature 0"]
    end

    MODEL["Ollama / Cloud LLM<br/>external model service"]

    USER --> BROWSER
    BROWSER --> HTML
    HTML -. styles .-> CSS
    HTML -. behavior .-> JS

    JS -->|"POST JSON: message, user_id"| API
    API --> ROUTE
    ROUTE --> ADAPTER
    ADAPTER -->|"onco_agent.invoke()"| GRAPH

    GRAPH --> STATE
    GRAPH --> ASSISTANT
    ASSISTANT --> PERSONA
    ASSISTANT --> LLM
    ASSISTANT --> GRAPH

    LLM --> MODEL
    MODEL --> LLM

    JS -->|"assistant reply"| BROWSER
    BROWSER --> USER
```

## Component Notes

- `frontend/app.js` is the only frontend code that makes HTTP requests.
- `backend/app/main.py` is the FastAPI boundary. It converts the web request into LangGraph messages.
- `backend/app/agent.py` owns the LLM, persona, state definition, and compiled graph.
- The graph is stateless per request today; each request starts a new message list.

## Related Files

- `frontend/index.html`
- `frontend/styles.css`
- `frontend/app.js`
- `backend/app/main.py`
- `backend/app/agent.py`
- `backend/tests/test_agent.py`
- `backend/tests/test_agent_graph.py`
```