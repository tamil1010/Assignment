"""LangGraph workflow: orchestrator -> conditional routing (Send, parallel) -> final response."""
import logging
import operator
from typing import Annotated, List, Optional, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from agents import (
    FINAL_PROMPT, ROUTER_PROMPT, build_orchestrator, build_specialists, get_llm, message_text,
)
from district_data import SUPPORTED_DISTRICTS, normalize_district

logger = logging.getLogger("smart_district")

# category -> graph node name
NODE_FOR = {"hospitals": "hospital_agent", "food": "food_agent", "shopping": "shopping_agent"}
ORDER = ["hospital_agent", "food_agent", "shopping_agent"]


class State(TypedDict):
    """Shared state. specialist_results uses a reducer so parallel branches append safely."""
    query: str
    requested_district: Optional[str]
    district: Optional[str]            # canonical key, None if unsupported
    categories: List[str]
    error: Optional[str]
    specialist_results: Annotated[list, operator.add]
    final_answer: str


class SpecialistInput(TypedDict):
    """Payload sent to each specialist through the Send API."""
    query: str
    district: str


def build_graph():
    llm = get_llm()
    orchestrator = build_orchestrator()
    specialists = build_specialists(llm)

    # ---- Node 1: orchestrator (one structured-output LLM call)
    def orchestrator_node(state: State) -> dict:
        logger.info("Orchestrator analysing query: %s", state["query"])
        try:
            decision = orchestrator.invoke([("system", ROUTER_PROMPT), ("human", state["query"])])
        except Exception as exc:
            logger.exception("Orchestrator failed")
            return {"error": f"Could not understand the request ({exc}).", "categories": []}
        categories = list(dict.fromkeys(decision.categories))  # de-duplicate, keep order
        district = normalize_district(decision.district)
        logger.info("Routing -> district=%s (canonical=%s), categories=%s",
                    decision.district, district, categories)
        return {"requested_district": decision.district, "district": district,
                "categories": categories, "error": None}

    # ---- Conditional routing: Send fans out to specialists in parallel
    def route(state: State):
        if state.get("error") or not state.get("district") or not state.get("categories"):
            return "final_response"  # unsupported/unclear: no specialists run
        payload = {"query": state["query"], "district": state["district"]}
        return [Send(NODE_FOR[c], payload) for c in state["categories"]]

    # ---- Specialist node factory (each wraps its own ReAct agent)
    def make_specialist(node_name: str, category: str):
        agent = specialists[category]

        def node(payload: SpecialistInput) -> dict:
            logger.info("Activated: %s", node_name)
            try:
                result = agent.invoke({"messages": [(
                    "user", f"District: {payload['district']}. User request: {payload['query']}")]})
                answer = message_text(result["messages"][-1].content)
            except Exception as exc:
                logger.exception("%s failed", node_name)
                answer = f"{node_name} could not complete the search ({exc})."
            return {"specialist_results": [{"agent": node_name, "answer": answer}]}

        return node

    # ---- Final response node
    def final_response_node(state: State) -> dict:
        logger.info("Final response node running")
        if state.get("error"):
            return {"final_answer": state["error"]}
        if not state.get("categories"):
            return {"final_answer": "I couldn't tell whether you want hospitals, food or shopping places. "
                                    "Please mention at least one."}
        if not state.get("district"):
            asked = state.get("requested_district")
            what = f"'{asked}'" if asked else "that district"
            return {"final_answer": f"Sorry, {what} is not supported. "
                                    f"Supported districts: {', '.join(d.title() for d in SUPPORTED_DISTRICTS)}."}
        results = sorted(state["specialist_results"], key=lambda r: ORDER.index(r["agent"]))
        combined = "\n\n".join(f"[{r['agent']}]\n{r['answer']}" for r in results)
        try:
            reply = llm.invoke([("system", FINAL_PROMPT),
                                ("human", f"User query: {state['query']}\n\nSpecialist outputs:\n{combined}")])
            return {"final_answer": message_text(reply.content)}
        except Exception:
            logger.exception("Final response failed")
            return {"final_answer": combined}  # fall back to raw specialist output

    # ---- Assemble the graph
    builder = StateGraph(State)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("hospital_agent", make_specialist("hospital_agent", "hospitals"))
    builder.add_node("food_agent", make_specialist("food_agent", "food"))
    builder.add_node("shopping_agent", make_specialist("shopping_agent", "shopping"))
    builder.add_node("final_response", final_response_node)

    builder.add_edge(START, "orchestrator")
    builder.add_conditional_edges(
        "orchestrator", route, ["hospital_agent", "food_agent", "shopping_agent", "final_response"])
    for name in ORDER:
        builder.add_edge(name, "final_response")  # fan-in: runs once after all branches finish
    builder.add_edge("final_response", END)

    return builder.compile()
