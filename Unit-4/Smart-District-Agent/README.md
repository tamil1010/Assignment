# Smart District Multi-Agent System (LangGraph + Gemini)

Orchestrator (Gemini structured output) -> conditional routing with the Send API ->
Hospital / Food / Shopping ReAct agents (parallel) -> final response node.

## Setup (VS Code, Windows PowerShell)
1. Open the Smart-District-Agent folder in VS Code.
2. Terminal -> New Terminal, then:

       python -m venv venv
       venv\Scripts\Activate.ps1
       pip install -r requirements.txt

   If activation is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
3. Put your key in `.env`: `GOOGLE_API_KEY=...`
4. In VS Code: Ctrl+Shift+P -> "Python: Select Interpreter" -> pick the venv.

## Run
    python main.py --demo   # runs all 5 scenarios
    python main.py          # interactive

## Test pieces independently
    python tools.py    # tools, no LLM
    python agents.py   # one specialist agent

## Files
- district_data.py: dataset + district validation (replace sample data with yours)
- tools.py: search_hospitals, search_food, search_shopping
- agents.py: Gemini setup, orchestrator schema, specialist ReAct agents, prompts
- graph.py: StateGraph, shared state, conditional routing, Send, final node
- main.py: CLI entry point
